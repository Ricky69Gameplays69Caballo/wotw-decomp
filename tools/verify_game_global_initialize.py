"""Differentially verify the GameGlobal initializer and owned allocations."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_800292E8", 0x800292E8
SELF, REC, HEAP = 0x81600000, 0x81830000, 0x81700000
REPORT = ROOT / "build/research/game-global-initialize-verification.json"
DEPENDENCIES = {
    0x8000916C: 1, 0x800E481C: 2, 0x80047E2C: 3, 0x800C6F38: 4,
    0x800062B0: 5, 0x80007540: 6, 0x8001009C: 7, 0x800144BC: 8,
    0x80009D54: 9, 0x8007A92C: 10, 0x80055614: 11, 0x8005F33C: 12,
    0x8000A074: 13, 0x800034A0: 14,
}


def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def add(rt, ra, rb): return 0x7C000214 | (rt << 21) | (ra << 16) | (rb << 11)
def addi(rt, ra, imm): return 0x38000000 | (rt << 21) | (ra << 16) | (imm & 0xFFFF)
def ori(ra, rs, imm): return 0x60000000 | (rs << 21) | (ra << 16) | (imm & 0xFFFF)
def lwz(rt, ra, disp): return 0x80000000 | (rt << 21) | (ra << 16) | (disp & 0xFFFF)
def stw(rs, ra, disp): return 0x90000000 | (rs << 21) | (ra << 16) | (disp & 0xFFFF)
def mulli(rt, ra, imm): return 0x1C000000 | (rt << 21) | (ra << 16) | (imm & 0xFFFF)
def rlwinm(ra, rs, sh, mb, me):
    return 0x54000000 | (rs << 21) | (ra << 16) | (sh << 11) | (mb << 6) | (me << 1)


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "game-global-init-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "game-global-init-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/game_global_initialize_candidates.cpp"
    obj, elf = out / "game_global_initialize.o", out / "game_global_initialize.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                    "-ffreestanding", "-fno-exceptions", "-fno-rtti",
                    "-fno-stack-protector", "-fno-pic", "-ffunction-sections",
                    "-nostdlib", "-c", str(source), "-o", str(obj)],
                   cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
                    str(ROOT / "research/game_global_initialize.ld"),
                    "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)],
                   cwd=ROOT, check=True)
    return elf


def install_stubs(machine):
    for address, ident in DEPENDENCIES.items():
        # All calls share a recorder. Allocation returns a sequential, 32-byte
        # aligned block; constructors return the pointer they received.
        w = [0x3CC08183, lwz(7, 6, 0), mulli(8, 7, 16),
             addi(9, 6, 0x20), add(9, 9, 8), addi(10, 0, ident),
             stw(10, 9, 0), stw(3, 9, 4), stw(4, 9, 8), stw(5, 9, 12),
             addi(7, 7, 1), stw(7, 6, 0)]
        if ident == 4:
            # Deterministic separated blocks. Initialized fields in the large
            # arena stay near its start, clear of later allocation fixtures.
            w += [lwz(7, 6, 4), mulli(7, 7, 0x4000),
                  0x3C608170, add(3, 3, 7), lwz(7, 6, 4),
                  addi(7, 7, 1), stw(7, 6, 4)]
        w += [0x4E800020]
        machine.cpu.mem_write(address, struct.pack(">" + "I" * len(w), *w))


def run(machine):
    machine.cpu.mem_write(SELF, bytes(0x2D900))
    machine.cpu.mem_write(REC, bytes(0x4000))
    machine.cpu.mem_write(0x801A5B44, SELF.to_bytes(4, "big"))
    install_stubs(machine)
    machine.call(NAME, SELF)
    count = int.from_bytes(machine.cpu.mem_read(REC, 4), "big")
    trace = [struct.unpack(">4I", machine.cpu.mem_read(REC + 0x20 + i * 16, 16))[:2]
             for i in range(count)]
    heap_end = HEAP + 0x80000
    return (trace, bytes(machine.cpu.mem_read(SELF, 0x2D900)),
            bytes(machine.cpu.mem_read(HEAP, heap_end - HEAP)), heap_end)


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, "gpr")}
    results = []
    for candidate in (False, True):
        machine = PowerPCMachine(dol, functions,
            **({"elf": elf, "use_original_symbols": False} if candidate else {}))
        results.append(run(machine))
    original, candidate = results
    if original != candidate:
        raise AssertionError({"trace_equal": original[0] == candidate[0],
                              "root_state_equal": original[1] == candidate[1],
                              "owned_heap_equal": original[2] == candidate[2],
                              "trace_lengths": (len(original[0]), len(candidate[0])),
                              "heap_ends": (hex(original[3]), hex(candidate[3]))})
    paths = ("baserom.dol", "asm/text_0x8001009c.s",
             "research/game_global_initialize_candidates.cpp",
             "research/game_global_initialize.ld", "tools/verify_game_global_initialize.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "source_sha256": {p: sha256(ROOT / p) for p in paths},
              "elf_path": "build/research/game_global_initialize.elf",
              "elf_sha256": sha256(elf), "per_function": {NAME: 1},
              "per_function_addresses": {NAME: ADDRESS},
              "cases": [{"scenario": "constructor startup with deterministic allocation fixtures",
                         "dependency_calls": len(original[0]), "allocation_calls": sum(x[0] == 4 for x in original[0]),
                         "owned_heap_bytes_compared": len(original[2]),
                         "root_object_bytes_compared": len(original[1])}],
              "scope": "One full-path differential run. All 14 external constructors/helpers are replaced by identical recorders; the allocator returns deterministic separated fixture blocks. Verification compares dependency call order and every explicit first argument, the 0x2D900-byte root object, and 0x80000 bytes of allocation memory. Unspecified volatile argument registers are excluded; dependency internals are outside this test."}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "dependency_calls": len(original[0]),
                      "allocation_calls": sum(x[0] == 4 for x in original[0]),
                      "heap_bytes": len(original[2]), "report": str(REPORT)}, indent=2))


if __name__ == "__main__": main()
