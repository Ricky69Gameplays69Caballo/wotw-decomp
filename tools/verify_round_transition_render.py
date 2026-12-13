"""Verify the transition-overlay renderer against the pristine DOL."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_80027F58", 0x80027F58
GAME, UI, REC = 0x81600000, 0x81601000, 0x81830000
REPORT = ROOT / "build/research/round-transition-render-verification.json"
SERVICES = {0x8000FFD4: 1, 0x800B44EC: 2, 0x8000B91C: 3}


def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "round-transition-render-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "round-transition-render-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/round_transition_render_candidates.cpp"
    obj, elf = out / "round_transition_render.o", out / "round_transition_render.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                    "-ffreestanding", "-fno-exceptions", "-fno-rtti",
                    "-fno-stack-protector", "-fno-pic", "-ffunction-sections",
                    "-nostdlib", "-c", str(source), "-o", str(obj)], cwd=ROOT,
                   env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
                    str(ROOT / "research/round_transition_render.ld"),
                    "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)],
                   cwd=ROOT, check=True)
    return elf


def add(rt, ra, rb): return 0x7C000214 | (rt << 21) | (ra << 16) | (rb << 11)
def addi(rt, ra, imm): return 0x38000000 | (rt << 21) | (ra << 16) | (imm & 0xFFFF)
def ori(ra, rs, imm): return 0x60000000 | (rs << 21) | (ra << 16) | (imm & 0xFFFF)
def lwz(rt, ra, disp): return 0x80000000 | (rt << 21) | (ra << 16) | (disp & 0xFFFF)
def stw(rs, ra, disp): return 0x90000000 | (rs << 21) | (ra << 16) | (disp & 0xFFFF)
def mulli(rt, ra, imm): return 0x1C000000 | (rt << 21) | (ra << 16) | (imm & 0xFFFF)
def stfd(fr, ra, disp): return 0xD8000000 | (fr << 21) | (ra << 16) | (disp & 0xFFFF)


def install_services(machine):
    for address, service_id in SERVICES.items():
        # Shared recorder layout: count, then records of id, r3-r5 and f1-f4.
        w = [0x3CC08183, ori(6, 6, 0), lwz(7, 6, 0), mulli(8, 7, 48),
             addi(9, 6, 4), add(9, 9, 8), addi(10, 0, service_id),
             stw(10, 9, 0), stw(3, 9, 4), stw(4, 9, 8), stw(5, 9, 12),
             stfd(1, 9, 16), stfd(2, 9, 24), stfd(3, 9, 32), stfd(4, 9, 40),
             addi(7, 7, 1), stw(7, 6, 0)]
        if service_id == 2:
            # Snapshot the caller's stack rectangle so differently placed
            # but equivalent local arrays compare by contents, not address.
            w += [addi(10, 6, 0x800)]
            for offset in (0, 4, 8, 12):
                w += [lwz(11, 5, offset), stw(11, 10, offset)]
        if service_id == 1:
            # Return a stable, distinct fixture string address for E0 and E1.
            w += [addi(3, 3, -0xE0), mulli(3, 3, 16),
                  0x3CE08160, ori(7, 7, 0x5000), add(3, 3, 7)]
        w += [0x4E800020]
        machine.cpu.mem_write(address, struct.pack(">" + "I" * len(w), *w))


def run(machine):
    machine.cpu.mem_write(REC, bytes(0x1000))
    machine.cpu.mem_write(GAME + 0x514, UI.to_bytes(4, "big"))
    machine.cpu.mem_write(0x801A5B44, GAME.to_bytes(4, "big"))
    machine.cpu.mem_write(UI, bytes(0x1000))
    # Deterministic layout rectangle and independent float constants.
    machine.cpu.mem_write(0x800F25F4, struct.pack(">4I", 0x101, 0x202, 0x303, 0x404))
    for address, value in ((0x800F2604, 0.625), (0x800F2608, 0.125),
                           (0x800F260C, 0.75), (0x800F2610, 0.2),
                           (0x800F2614, 0.3), (0x800F2618, 0.8)):
        machine.cpu.mem_write(address, struct.pack(">f", value))
    machine.cpu.mem_write(0x80173E48, (0xAABBCCDD).to_bytes(4, "big"))
    install_services(machine)
    machine.call(NAME)
    count = int.from_bytes(machine.cpu.mem_read(REC, 4), "big")
    events = []
    for i in range(count):
        b = machine.cpu.mem_read(REC + 4 + i * 48, 48)
        ident, r3, r4, r5 = struct.unpack(">4I", b[:16])
        floats = struct.unpack(">4d", b[16:48])
        events.append((ident, r3, r4, r5, tuple(struct.pack(">d", x).hex() for x in floats)))
    state = bytes(machine.cpu.mem_read(UI, 0xA00))
    rect = bytes(machine.cpu.mem_read(REC + 0x800, 16))
    return events, state, rect


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, "gpr")}
    observations = []
    for candidate in (False, True):
        machine = PowerPCMachine(dol, functions,
            **({"elf": elf, "use_original_symbols": False} if candidate else {}))
        observations.append(run(machine))
    original, candidate = observations
    # The render calls can legitimately leave unspecified FPR slots different;
    # compare all integer arguments and the floats explicitly used by each API.
    normalized = []
    for events, _, _rect in observations:
        out = []
        for ident, r3, r4, r5, fp in events:
            used = {1: (), 2: (0, 1, 2, 3), 3: (0, 1)}[ident]
            out.append((ident, r3, r4, None if ident in (2, 3) else r5,
                        tuple(fp[j] for j in used)))
        normalized.append(out)
    if (normalized[0] != normalized[1] or original[1] != candidate[1]
            or original[2] != candidate[2]):
        raise AssertionError({"original_trace": normalized[0], "candidate_trace": normalized[1],
                              "ui_state_equal": original[1] == candidate[1],
                              "rect_contents_equal": original[2] == candidate[2]})
    files = ("baserom.dol", "research/round_transition_render_candidates.cpp",
             "research/round_transition_render.ld", "tools/verify_round_transition_render.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "source_sha256": {p: sha256(ROOT / p) for p in files},
              "elf_path": "build/research/round_transition_render.elf",
              "elf_sha256": sha256(elf), "per_function": {NAME: 1},
              "per_function_addresses": {NAME: ADDRESS},
              "cases": [{"fixture": "deterministic UI globals and layout bounds",
                         "service_calls": len(normalized[0]), "ui_state_bytes": len(original[1]),
                         "render_rect_words": list(struct.unpack(">4I", original[2]))}],
              "scope": "One controlled full-path differential execution. Original and candidate share identical text-lookup and render recorders; the three UI setter functions execute from the original DOL in both runs. Verifies service call order/arguments, relevant FPR arguments and the resulting UI state.",
              "trace": normalized[0]}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "service_calls": len(normalized[0]), "report": str(REPORT)}, indent=2))


if __name__ == "__main__": main()
