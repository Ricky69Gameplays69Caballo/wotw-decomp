"""Differentially verify the 508-byte scene-object initializer."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_80028078", 0x80028078
SELF, GAME_STATE, REC, METHOD = 0x81600000, 0x81610000, 0x81830000, 0x810F0000
VTABLE = 0x81620000
OBJECTS = (0x81630000, 0x81630100, 0x81630200, 0x81630300)
DEPENDENCIES = {0x80014460: 1, 0x8001083C: 2, 0x80012AD0: 3,
                0x80012AC0: 4, 0x80011420: 5, METHOD: 6}
REPORT = ROOT / "build/research/scene-object-initialize-verification.json"


def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def add(rt, ra, rb): return 0x7C000214 | (rt << 21) | (ra << 16) | (rb << 11)
def addi(rt, ra, imm): return 0x38000000 | (rt << 21) | (ra << 16) | (imm & 0xFFFF)
def ori(ra, rs, imm): return 0x60000000 | (rs << 21) | (ra << 16) | (imm & 0xFFFF)
def lwz(rt, ra, disp): return 0x80000000 | (rt << 21) | (ra << 16) | (disp & 0xFFFF)
def stw(rs, ra, disp): return 0x90000000 | (rs << 21) | (ra << 16) | (disp & 0xFFFF)
def mulli(rt, ra, imm): return 0x1C000000 | (rt << 21) | (ra << 16) | (imm & 0xFFFF)


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "scene-object-init-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "scene-object-init-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/scene_object_initialize_candidates.cpp"
    obj, elf = out / "scene_object_initialize.o", out / "scene_object_initialize.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                    "-ffreestanding", "-fno-exceptions", "-fno-rtti",
                    "-fno-stack-protector", "-fno-pic", "-ffunction-sections",
                    "-nostdlib", "-c", str(source), "-o", str(obj)],
                   cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
                    str(ROOT / "research/scene_object_initialize.ld"),
                    "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)],
                   cwd=ROOT, check=True)
    return elf


def install_stub(machine, address, ident):
    words = [0x3CC08183, lwz(7, 6, 0), mulli(8, 7, 16),
             addi(9, 6, 0x20), add(9, 9, 8), addi(10, 0, ident),
             stw(10, 9, 0), stw(3, 9, 4), stw(4, 9, 8), stw(5, 9, 12),
             addi(7, 7, 1), stw(7, 6, 0), 0x4E800020]
    machine.cpu.mem_write(address, struct.pack(">" + "I" * len(words), *words))


def install_services(machine):
    # Neighboring dependencies (notably 0x80012AC0 and 0x80012AD0) are closer
    # than a recorder body. Replace each entry with a one-instruction branch to
    # an isolated recorder, preserving the caller's LR.
    for address, ident in DEPENDENCIES.items():
        if address == METHOD:
            continue
        target = 0x810F1000 + ident * 0x100
        delta = target - address
        machine.cpu.mem_write(address, struct.pack(">I", 0x48000000 | (delta & 0x03FFFFFC)))
        install_stub(machine, target, ident)
    install_stub(machine, METHOD, 6)
    install_stub(machine, METHOD + 0x80, 7)


def setup(machine, reverse, seed):
    machine.cpu.mem_write(SELF, bytes(0x3600))
    machine.cpu.mem_write(GAME_STATE, bytes(0x600))
    machine.cpu.mem_write(REC, bytes(0x1000))
    machine.cpu.mem_write(SELF + 0x518, GAME_STATE.to_bytes(4, "big"))
    machine.cpu.mem_write(SELF + 0x1C, VTABLE.to_bytes(4, "big"))
    machine.cpu.mem_write(VTABLE + 0x50, ((-8) & 0xFFFF).to_bytes(2, "big"))
    machine.cpu.mem_write(VTABLE + 0x54, METHOD.to_bytes(4, "big"))
    for i, obj in enumerate(OBJECTS):
        machine.cpu.mem_write(obj + 0x20, ((-12 + i * 7) & 0xFFFF).to_bytes(2, "big"))
        machine.cpu.mem_write(obj + 0x24, (METHOD + 0x80).to_bytes(4, "big"))
    for off, obj in zip((0x20F8, 0x20F8 + 0x2BC, 0x1270, 0x1270 + 0x740), OBJECTS):
        machine.cpu.mem_write(SELF + off, obj.to_bytes(4, "big"))
    for i in range(2):
        machine.cpu.mem_write(GAME_STATE + 0x56B + i * 0x17, bytes(((seed * 3 + i * 9) & 0xFF,)))
        machine.cpu.mem_write(SELF + 0x1240 + i * 0x740, struct.pack(">f", 1.25 + seed + i))
        machine.cpu.mem_write(SELF + 0x60 + i * 0x8F0, struct.pack(">f", -0.5 - seed - i))
    machine.cpu.mem_write(0x801A5B44, SELF.to_bytes(4, "big"))
    machine.cpu.mem_write(0x801A5BF0, reverse.to_bytes(4, "big"))
    machine.cpu.mem_write(0x800F262C, struct.pack(">f", 0.125 + seed))
    machine.cpu.mem_write(0x800F2630, struct.pack(">f", 0.75 - seed))
    install_services(machine)


def run(machine, reverse, seed):
    setup(machine, reverse, seed)
    machine.call(NAME, SELF)
    count = int.from_bytes(machine.cpu.mem_read(REC, 4), "big")
    raw = [struct.unpack(">4I", machine.cpu.mem_read(REC + 0x20 + i * 16, 16))
           for i in range(count)]
    relevant = {1: (0,), 2: (0, 1), 3: (0, 1), 4: (0, 1),
                5: (0, 1, 2), 6: (0, 1, 2), 7: (0,)}
    trace = [(row[0],) + tuple(row[j + 1] for j in relevant[row[0]]) for row in raw]
    return trace, bytes(machine.cpu.mem_read(SELF, 0x3600)), bytes(machine.cpu.mem_read(GAME_STATE, 0x600))


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, None)}
    cases = []
    for reverse, seed in ((0, 0), (1, 1), (0, 2), (1, 3)):
        observations = []
        for candidate in (False, True):
            machine = PowerPCMachine(dol, functions,
                **({"elf": elf, "use_original_symbols": False} if candidate else {}))
            observations.append(run(machine, reverse, seed))
        if observations[0] != observations[1]:
            raise AssertionError({"reverse": reverse, "seed": seed,
                                  "trace_equal": observations[0][0] == observations[1][0],
                                  "object_equal": observations[0][1] == observations[1][1],
                                  "game_state_equal": observations[0][2] == observations[1][2],
                                  "original_trace": observations[0][0],
                                  "candidate_trace": observations[1][0]})
        cases.append({"reverse_flag": reverse, "seed": seed,
                      "dependency_calls": len(observations[0][0]),
                      "object_bytes": len(observations[0][1]),
                      "game_state_bytes": len(observations[0][2])})
    paths = ("baserom.dol", "asm/text_0x8001009c.s",
             "research/scene_object_initialize_candidates.cpp",
             "research/scene_object_initialize.ld", "tools/verify_scene_object_initialize.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "source_sha256": {p: sha256(ROOT / p) for p in paths},
              "elf_path": "build/research/scene_object_initialize.elf",
              "elf_sha256": sha256(elf), "per_function": {NAME: len(cases)},
              "per_function_addresses": {NAME: ADDRESS}, "cases": cases,
              "scope": "Four differential cases exercise both global-flag float paths, two player iterations, both this-adjusted setup calls, object virtual methods, input reset calls and state initialization. All six called methods use identical recorders in original and candidate; their internals are excluded."}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "comparisons": len(cases), "dependency_calls_per_case": cases[0]["dependency_calls"],
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__": main()
