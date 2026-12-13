"""Verify the round-state transition and PostEvent arguments against the DOL."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_80027ED0", 0x80027ED0
POST_EVENT = 0x80003604
GAME_GLOBAL, GAME, STATE, EVENT_MANAGER, RECORDER = (
    0x801A5B44, 0x81600000, 0x81640000, 0x817E0000, 0x81800000)
REPORT = ROOT / "build/research/round-transition-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "round-transition-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "round-transition-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/round_transition_candidates.cpp"
    obj, elf = out / "round_transition.o", out / "round_transition.elf"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-fno-pic", "-ffunction-sections", "-nostdlib", "-c", str(source),
        "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/round_transition.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def install_post_event_recorder(machine):
    # Store r3-r6 at RECORDER and return to the caller.
    words = (0x3CE08180, 0x60E70000, 0x90670000, 0x90870004,
             0x90A70008, 0x90C7000C, 0x4E800020)
    machine.cpu.mem_write(POST_EVENT, struct.pack(">7I", *words))


def prepare(machine, seed):
    machine.cpu.mem_write(GAME, bytes(0x2E000))
    machine.cpu.mem_write(STATE, bytes(0x700))
    machine.cpu.mem_write(GAME_GLOBAL, GAME.to_bytes(4, "big"))
    machine.cpu.mem_write(GAME + 0x518, STATE.to_bytes(4, "big"))
    machine.cpu.mem_write(GAME + 0x2D884, EVENT_MANAGER.to_bytes(4, "big"))
    initial = (0xA5C31F00 ^ (seed * 0x01010101)) & 0xFFFFFFFF
    machine.cpu.mem_write(STATE + 0x5D0, initial.to_bytes(4, "big"))
    machine.cpu.mem_write(RECORDER, bytes(16))
    install_post_event_recorder(machine)
    return initial


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, None)}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf, use_original_symbols=True)
    cases = []
    for seed in range(12):
        initial = [prepare(machine, seed) for machine in (original, candidate)]
        for machine in (original, candidate):
            machine.call(NAME)
        snapshots = []
        for machine in (original, candidate):
            cleared = int.from_bytes(machine.cpu.mem_read(STATE + 0x5D0, 4), "big")
            event = tuple(int.from_bytes(machine.cpu.mem_read(RECORDER + i * 4, 4), "big")
                          for i in range(4))
            snapshots.append((cleared, event))
        expected = (0, (EVENT_MANAGER, 0x102, 3, 0))
        if snapshots[0] != snapshots[1] or snapshots[0] != expected:
            raise AssertionError({"seed": seed, "initial": initial,
                                  "observed": snapshots, "expected": expected})
        cases.append({"seed": seed, "initial_state_word": initial[0],
                      "cleared_state_word": snapshots[0][0],
                      "posted_event": snapshots[0][1]})

    files = ("baserom.dol", "research/round_transition_candidates.cpp",
             "research/round_transition.ld", "tools/verify_round_transition.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {path: sha256(ROOT / path) for path in files},
        "elf_path": "build/research/round_transition.elf", "elf_sha256": sha256(elf),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
        "cases": cases,
        "scope": "Pristine DOL and C candidate matched in 12 state-value scenarios: clear the pointed-to state word and forward event 0x102 with arguments 3 and 0. The same argument recorder stub replaces PostEvent in both executions.",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "comparisons": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
