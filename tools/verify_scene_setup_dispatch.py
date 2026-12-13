"""Differentially verify the per-player scene setup sequence and early exit."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_8001FACC", 0x8001FACC
DEPENDENCIES = {
    0x8001FD74: (1, None), 0x8001FE7C: (2, None), 0x80020130: (3, None),
    0x80020978: (4, 0), 0x8001FB50: (5, None), 0x8001FC18: (6, None),
}
SCENE, RECORDER = 0x81680000, 0x81830000
REPORT = ROOT / "build/research/scene-setup-dispatch-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "scene-setup-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "scene-setup-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/scene_setup_dispatch_candidates.cpp"
    obj, elf = out / "scene_setup_dispatch.o", out / "scene_setup_dispatch.elf"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-fno-pic", "-ffunction-sections", "-nostdlib", "-c", str(source),
        "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/scene_setup_dispatch.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def add(rt, ra, rb):
    return 0x7C000214 | (rt << 21) | (ra << 16) | (rb << 11)


def addi(rt, ra, imm):
    return 0x38000000 | (rt << 21) | (ra << 16) | (imm & 0xFFFF)


def lwz(rt, ra, disp):
    return 0x80000000 | (rt << 21) | (ra << 16) | (disp & 0xFFFF)


def stw(rs, ra, disp):
    return 0x90000000 | (rs << 21) | (ra << 16) | (disp & 0xFFFF)


def mulli(rt, ra, imm):
    return 0x1C000000 | (rt << 21) | (ra << 16) | (imm & 0xFFFF)


def recorder_stub(call_id, trigger_index=None, trigger_result=0):
    words = [0x3CC08183, 0x60C60000, lwz(7, 6, 0), mulli(8, 7, 12),
             addi(9, 6, 4), add(9, 9, 8), addi(10, 0, call_id),
             stw(10, 9, 0), stw(3, 9, 4), stw(4, 9, 8),
             addi(7, 7, 1), stw(7, 6, 0)]
    if trigger_index is None:
        words.extend((addi(3, 0, 0), 0x4E800020))
    else:
        words.extend((0x2C040000 | (trigger_index & 0xFFFF), 0x4182000C,
                      addi(3, 0, 0), 0x4E800020,
                      addi(3, 0, trigger_result), 0x4E800020))
    return struct.pack(">" + "I" * len(words), *words)


def install_stubs(machine, target, result):
    for address, (call_id, _) in DEPENDENCIES.items():
        if address == 0x80020978:
            stub = recorder_stub(call_id, target, result)
        else:
            stub = recorder_stub(call_id)
        machine.cpu.mem_write(address, stub)


def expected_trace(target, result):
    trace = [(1, SCENE, None)]
    early = False
    for player in range(4):
        trace.extend(((2, SCENE, player), (3, SCENE, player), (4, SCENE, player)))
        if target == player and result == 4:
            early = True
            break
    if not early:
        trace.extend(((5, SCENE, None), (6, SCENE, None)))
    return trace, (4 if early else 11)


def run(machine, target, result):
    machine.cpu.mem_write(RECORDER, bytes(0x400))
    install_stubs(machine, target, result)
    returned = machine.call(NAME, SCENE)
    count = int.from_bytes(machine.cpu.mem_read(RECORDER, 4), "big")
    records = []
    for i in range(count):
        call_id, arg0, arg1 = struct.unpack(">III", machine.cpu.mem_read(RECORDER + 4 + 12 * i, 12))
        records.append((call_id, arg0, arg1))
    # The DOL leaves r4 unspecified on one-argument calls; compare it only on
    # the three per-player dependency paths where it is an explicit argument.
    normalized = [(call_id, arg0, arg1 if call_id in (2, 3, 4) else None)
                  for call_id, arg0, arg1 in records]
    return returned, normalized


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, "gpr")}
    cases = []
    scenarios = [(-1, 0), (-1, 4)] + [(index, result) for index in range(4) for result in (3, 4)]
    for target, result in scenarios:
        expected, expected_return = expected_trace(target, result)
        # Use a fresh emulator per scenario so global/static mutations from
        # earlier calls cannot influence the following branch fixture.
        original = PowerPCMachine(dol, functions)
        candidate = PowerPCMachine(dol, functions, elf=elf, use_original_symbols=False)
        observations = [run(machine, target, result) for machine in (original, candidate)]
        if observations != [(expected_return, expected), (expected_return, expected)]:
            raise AssertionError({"target": target, "result": result,
                                  "observed": observations,
                                  "expected": (expected_return, expected)})
        cases.append({"target_index": target, "configured_status": result,
                      "return": expected_return, "calls": len(expected)})

    files = ("baserom.dol", "research/scene_setup_dispatch_candidates.cpp",
             "research/scene_setup_dispatch.ld", "tools/verify_scene_setup_dispatch.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {path: sha256(ROOT / path) for path in files},
        "elf_path": "build/research/scene_setup_dispatch.elf", "elf_sha256": sha256(elf),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
        "cases": cases,
        "scope": "Original and C orchestration matched 10 scenarios: no completion, status 3 (which must continue), and status 4 at each of four slots. The six called routines use identical per-call recorders/return fixtures in both executions; verification covers ordering, explicit player indices, early exit, fallback sequence and returned status, not dependency internals.",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "comparisons": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
