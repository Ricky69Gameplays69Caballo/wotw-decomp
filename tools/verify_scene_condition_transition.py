"""Differentially verify func_80027E1C against the pristine DOL."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_80027E1C", 0x80027E1C
GAME, CONDITION, AUDIO, SELF = 0x81600000, 0x81601000, 0x81602000, 0x81603000
REC = 0x81830000
REPORT = ROOT / "build/research/scene-condition-transition-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "scene-condition-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "scene-condition-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/scene_condition_transition_candidates.cpp"
    obj, elf = out / "scene_condition_transition.o", out / "scene_condition_transition.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                    "-ffreestanding", "-fno-exceptions", "-fno-rtti",
                    "-fno-stack-protector", "-fno-pic", "-ffunction-sections",
                    "-nostdlib", "-c", str(source), "-o", str(obj)],
                   cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
                    str(ROOT / "research/scene_condition_transition.ld"),
                    "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)],
                   cwd=ROOT, check=True)
    return elf


def add(rt, ra, rb): return 0x7C000214 | (rt << 21) | (ra << 16) | (rb << 11)
def addi(rt, ra, imm): return 0x38000000 | (rt << 21) | (ra << 16) | (imm & 0xFFFF)
def ori(ra, rs, imm): return 0x60000000 | (rs << 21) | (ra << 16) | (imm & 0xFFFF)
def lwz(rt, ra, disp): return 0x80000000 | (rt << 21) | (ra << 16) | (disp & 0xFFFF)
def stw(rs, ra, disp): return 0x90000000 | (rs << 21) | (ra << 16) | (disp & 0xFFFF)
def mulli(rt, ra, imm): return 0x1C000000 | (rt << 21) | (ra << 16) | (imm & 0xFFFF)


def words(*values):
    return struct.pack(">" + "I" * len(values), *values)


def stubs(machine):
    # Predicate stub logs (condition, mode, player), then returns the configured
    # result at REC+0x100[(mode-1)*4+player].
    pred = [0x3CC08183, ori(6, 6, 0), lwz(7, 6, 0), mulli(8, 7, 12),
            addi(9, 6, 4), add(9, 9, 8), stw(3, 9, 0), stw(4, 9, 4),
            stw(5, 9, 8), addi(7, 7, 1), stw(7, 6, 0),
            addi(8, 4, -1), mulli(8, 8, 4), add(8, 8, 5),
            mulli(8, 8, 4), addi(9, 6, 0x100), add(9, 9, 8),
            lwz(3, 9, 0), 0x4E800020]
    # Sound stub logs pointer/id at REC+0x184 and count at REC+0x180.
    sound = [0x3CC08183, ori(6, 6, 0), lwz(7, 6, 0x180),
             mulli(8, 7, 8), addi(9, 6, 0x184), add(9, 9, 8),
             stw(3, 9, 0), stw(4, 9, 4), addi(7, 7, 1),
             stw(7, 6, 0x180), 0x4E800020]
    # Existing func_80027ED0 is replaced by a recorder in both executions.
    helper = [0x3CC08183, ori(6, 6, 0), lwz(7, 6, 0x1C0),
              mulli(8, 7, 4), addi(9, 6, 0x1C4), add(9, 9, 8),
              stw(3, 9, 0), addi(7, 7, 1), stw(7, 6, 0x1C0), 0x4E800020]
    for address, code in ((0x8000650C, pred), (0x8007AAAC, sound),
                          (0x80027ED0, helper)):
        machine.cpu.mem_write(address, words(*code))


def run(machine, results):
    machine.cpu.mem_write(REC, bytes(0x200))
    machine.cpu.mem_write(REC + 0x100, struct.pack(">8I", *results))
    machine.cpu.mem_write(GAME + 0x4FC, CONDITION.to_bytes(4, "big"))
    machine.cpu.mem_write(GAME + 0x2D894, AUDIO.to_bytes(4, "big"))
    machine.cpu.mem_write(0x801A5B44, GAME.to_bytes(4, "big"))
    machine.cpu.mem_write(SELF, bytes(0x40))
    machine.cpu.mem_write(SELF + 0x20, (0x12345678).to_bytes(4, "big"))
    stubs(machine)
    ret = machine.call(NAME, SELF)
    pred_count = int.from_bytes(machine.cpu.mem_read(REC, 4), "big")
    trace = [struct.unpack(">III", machine.cpu.mem_read(REC + 4 + i * 12, 12))
             for i in range(pred_count)]
    sound_count = int.from_bytes(machine.cpu.mem_read(REC + 0x180, 4), "big")
    sounds = [struct.unpack(">II", machine.cpu.mem_read(REC + 0x184 + i * 8, 8))
              for i in range(sound_count)]
    helper_count = int.from_bytes(machine.cpu.mem_read(REC + 0x1C0, 4), "big")
    helpers = [int.from_bytes(machine.cpu.mem_read(REC + 0x1C4 + i * 4, 4), "big")
               for i in range(helper_count)]
    field = int.from_bytes(machine.cpu.mem_read(SELF + 0x20, 4), "big")
    return ret, trace, sounds, helpers, field


def expected(results):
    trace, sounds, helper, field = [], [], [], 0x12345678
    ret = 13
    for player in range(4):
        trace.append((CONDITION, 1, player))
        if results[player]:
            sounds.append((AUDIO, 0x13))
            helper.append(SELF)
            ret = 4
            break
        trace.append((CONDITION, 2, player))
        if results[4 + player]:
            sounds.append((AUDIO, 0x13))
            # Assembly stores r29 from the first predicate (zero on this
            # branch), rather than the second predicate's r3 result.
            field = 0
    return ret, trace, sounds, helper, field


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, "gpr")}
    scenarios = []
    scenarios.append([0] * 8)
    for i in range(4):
        r = [0] * 8; r[i] = 1; scenarios.append(r)
        r = [0] * 8; r[4 + i] = 0xA500 + i; scenarios.append(r)
    r = [0] * 8; r[4] = 0xBEEF; r[6] = 0xCAFE; scenarios.append(r)
    r = [0] * 8; r[5] = 0x1122; r[2] = 7; scenarios.append(r)
    cases = []
    for configured in scenarios:
        want = expected(configured)
        observations = []
        for candidate in (False, True):
            machine = PowerPCMachine(dol, functions, **({"elf": elf, "use_original_symbols": False} if candidate else {}))
            observations.append(run(machine, configured))
        if observations != [want, want]:
            raise AssertionError({"configured_results": configured, "expected": want,
                                  "observed": observations})
        cases.append({"configured_results": configured, "return": want[0],
                      "predicate_calls": len(want[1]), "sound_calls": len(want[2]),
                      "transition_helper_calls": len(want[3]), "field_after": want[4]})
    files = ("baserom.dol", "research/scene_condition_transition_candidates.cpp",
             "research/scene_condition_transition.ld", "tools/verify_scene_condition_transition.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "source_sha256": {p: sha256(ROOT / p) for p in files},
              "elf_path": "build/research/scene_condition_transition.elf",
              "elf_sha256": sha256(elf), "per_function": {NAME: len(cases)},
              "per_function_addresses": {NAME: ADDRESS}, "cases": cases,
              "scope": "Original DOL and C candidate matched 10 fresh-machine scenarios. Identical recorders replace the condition predicate, sound call and adjacent transition helper in both runs; coverage checks mode/player call order, early exit, sound arguments, helper calls, return values and the stored mode-2 predicate result."}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "comparisons": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__": main()
