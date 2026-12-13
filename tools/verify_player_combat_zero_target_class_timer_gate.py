"""Verify the class 2-4 timer and distance gate in func_8004AFAC."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_28,
    UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_FPR10, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACZeroTargetClassTimerGatePath"
START = 0x8004C2DC
ROUTES = (0x8004C378, 0x8004C418)
SELF, INPUT, OUTPUT = 0x81330000, 0x81E00000, 0x81D00000
FRAME, CANDIDATE_FRAME = STACK - 0x90, 0x81D10000
FPS_GLOBAL = 0x800FC960
REPORT = ROOT / "build/research/player-combat-zero-target-class-timer-gate-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case, seed, candidate=False):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    fps, countdown, distance, stack_flag, r28, r29 = case
    rng = random.Random(seed)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">f", instance, 0x20, countdown)
    struct.pack_into(">f", instance, 0x0C, 123.0)
    struct.pack_into(">f", instance, 0x8C, distance)
    cpu.mem_write(SELF, bytes(instance))
    frame_address = CANDIDATE_FRAME if candidate else FRAME
    frame = bytearray(rng.getrandbits(8) for _ in range(0x120))
    struct.pack_into(">I", frame, 0x78, stack_flag)
    cpu.mem_write(frame_address, bytes(frame))
    cpu.mem_write(FPS_GLOBAL, struct.pack(">I", fps & 0xFFFFFFFF))
    cpu.mem_write(INPUT, struct.pack(">IIII", SELF, frame_address, r28, r29))
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_28, r28)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_FPR10, 0)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_class_timer_gate")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    captured = {"route": None}

    def stop_at_route(cpu, address, size, data):
        if address in ROUTES:
            captured["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_route)
    rng = random.Random(0xC2DC)
    countdowns = (-float("inf"), -100.0, -1.0, -0.0001, -0.0, 0.0,
                  0.0001, 1.0, 30.0, float("inf"), float("nan"))
    distances = (-1.0, 0.0, 29.999, 30.0, 30.001, 100.0, float("inf"), float("nan"))
    cases = []
    for fps in (0, 1, 2, 30, 60, 255, 0xFFFFFFFF):
        for countdown in countdowns:
            for distance in distances:
                for stack_flag in (0, 1, 0xFFFFFFFF):
                    cases.append((fps, countdown, distance, stack_flag,
                                  rng.getrandbits(32), rng.getrandbits(32)))
    for _ in range(2048):
        fps = rng.choice((0, 1, 30, 60, 255, 0xFFFFFFFF, rng.getrandbits(32)))
        to_float = lambda: struct.unpack(">f", struct.pack(">I", rng.getrandbits(32)))[0]
        cases.append((fps, to_float(), to_float(), rng.getrandbits(32),
                      rng.getrandbits(32), rng.getrandbits(32)))

    for index, case in enumerate(cases):
        seed = 0xC2DC0000 + index
        setup(original, case, seed)
        captured["route"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=160)
        if captured["route"] is None:
            raise AssertionError({"case": index, "reason": "DOL reached no expected route",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)

        setup(candidate, case, seed, candidate=True)
        candidate.cpu.mem_write(OUTPUT, bytes(12))
        candidate.call(NAME, INPUT, OUTPUT, instruction_budget=160)
        route, r28, r29 = struct.unpack(">III", candidate.cpu.mem_read(OUTPUT, 12))
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        if (route != captured["route"] or r28 != expected_r28 or r29 != expected_r29 or
                actual_self != expected_self):
            diffs = [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b]
            raise AssertionError({"case": index, "input": case,
                "expected_route": hex(captured["route"]), "actual_route": hex(route),
                "expected_r28": hex(expected_r28), "actual_r28": hex(r28),
                "expected_r29": hex(expected_r29), "actual_r29": hex(r29),
                "self_diffs": diffs[:20]})

    source = ROOT / "research/player_combat_zero_target_class_timer_gate.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_class_timer_gate.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1, "routes": [hex(x) for x in ROUTES],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [],
        "scope": "Covers the class 2-4 secondary timer sentinel/decrement, 30-unit distance and stack-flag gate, and conditional r29 bit 0x4000 route from 0x8004C2DC to C378 or C418. Compares full instance memory, r28/r29, and exact route. Tests FPS zero and boundaries, countdown and distance edges, unordered/infinite floats, stack flags, and random values. The subsequent C378 target response logic is outside this path claim.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_class_timer_gate.cpp": sha(source),
            "research/player_combat_zero_target_class_timer_gate.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_class_timer_gate.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_class_timer_gate.elf", "elf_sha256": sha(elf),
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL zero-target class timer-gate comparisons")


if __name__ == "__main__":
    main()
