"""Verify the zero-target CR4, class-7, and distance gate in func_8004AFAC."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_27,
    UC_PPC_REG_30, UC_PPC_REG_31, UC_PPC_REG_CR, UC_PPC_REG_FPR31,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACZeroTargetDistanceGatePath"
START, ROUTE = 0x8004C178, 0x8004C1BC
SELF, INPUT, OUTPUT = 0x81330000, 0x81E00000, 0x81D00000
FRAME, CANDIDATE_FRAME = STACK - 0x90, 0x81D10000
REPORT = ROOT / "build/research/player-combat-zero-target-distance-gate-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def float_bits(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]


def float_fpr(value):
    rounded = struct.unpack(">f", struct.pack(">f", value))[0]
    return struct.unpack(">Q", struct.pack(">d", rounded))[0]


def fpr_float(bits):
    value = struct.unpack(">d", struct.pack(">Q", bits))[0]
    return struct.unpack(">f", struct.pack(">f", value))[0]


def setup(machine, case, seed, candidate=False):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    target_class, condition_register, threshold, distance, timer, stack_flag = case
    rng = random.Random(seed)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">f", instance, 0x8C, distance)
    struct.pack_into(">f", instance, 0x1C, timer)
    cpu.mem_write(SELF, bytes(instance))
    frame_address = CANDIDATE_FRAME if candidate else FRAME
    frame = bytearray(rng.getrandbits(8) for _ in range(0x120))
    struct.pack_into(">I", frame, 0x78, stack_flag)
    cpu.mem_write(frame_address, bytes(frame))
    cpu.mem_write(INPUT, struct.pack(">IIIII", SELF, frame_address,
                                     target_class & 0xFFFFFFFF,
                                     condition_register, float_bits(threshold)))
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_27, 0)
    cpu.reg_write(UC_PPC_REG_30, target_class & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_CR, condition_register)
    cpu.reg_write(UC_PPC_REG_FPR31, float_fpr(threshold))
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_distance_gate")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    captured = {"route": None}

    def stop_at_join(cpu, address, size, data):
        if address == ROUTE:
            captured["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)
    rng = random.Random(0xC178)
    classes = (-100, -8, -1, 0, 1, 2, 4, 5, 6, 7, 8, 100, -0x80000000, 0x7FFFFFFF)
    thresholds = (0.0, 15.0, 30.0, 75.0, 200.0, 327755.0)
    distances = (-1.0, 0.0, 14.999, 15.0, 30.0, 199.99, 200.0,
                 float("nan"), float("inf"), float("-inf"))
    cases = []
    for target_class in classes:
        for threshold in thresholds:
            for distance in distances:
                for cr4_equal in (False, True):
                    cr = rng.getrandbits(32) & ~(0xF << 12)
                    cr |= (2 if cr4_equal else rng.choice((0, 1, 4, 8))) << 12
                    cases.append((target_class, cr, threshold, distance,
                                  rng.choice((-1.0, 0.0, 1.0)),
                                  rng.choice((0, 1, 0xFFFFFFFF))))
    for _ in range(2048):
        target_class = rng.choice((rng.randint(-32, 32), -0x80000000, 0x7FFFFFFF))
        cr = rng.getrandbits(32)
        threshold = rng.choice(thresholds)
        distance = struct.unpack(">f", struct.pack(">I", rng.getrandbits(32)))[0]
        timer = struct.unpack(">f", struct.pack(">I", rng.getrandbits(32)))[0]
        cases.append((target_class, cr, threshold, distance, timer, rng.getrandbits(32)))

    for index, case in enumerate(cases):
        seed = 0xC1780000 + index
        setup(original, case, seed)
        captured["route"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=128)
        if captured["route"] != ROUTE:
            raise AssertionError({"case": index, "reason": "DOL did not reach C1BC",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_cr = original.cpu.reg_read(UC_PPC_REG_27)
        expected_threshold = fpr_float(original.cpu.reg_read(UC_PPC_REG_FPR31))

        setup(candidate, case, seed, candidate=True)
        candidate.cpu.mem_write(OUTPUT, bytes(12))
        candidate.call(NAME, INPUT, OUTPUT, instruction_budget=160)
        route, actual_threshold, actual_cr = struct.unpack(">IfI", candidate.cpu.mem_read(OUTPUT, 12))
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        if (route != ROUTE or actual_self != expected_self or actual_cr != expected_cr or
                float_bits(actual_threshold) != float_bits(expected_threshold)):
            diffs = [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b]
            raise AssertionError({"case": index, "input": case,
                "expected_route": hex(ROUTE), "actual_route": hex(route),
                "expected_cr": hex(expected_cr), "actual_cr": hex(actual_cr),
                "expected_threshold": expected_threshold,
                "actual_threshold": actual_threshold, "self_diffs": diffs[:24]})

    source = ROOT / "research/player_combat_zero_target_distance_gate.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_distance_gate.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1, "routes": [hex(ROUTE)],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [],
        "scope": "Covers the zero-target CR4 threshold clear, class-7 override, distance comparison and conditional countdown sentinel store from 0x8004C178 through C1BC. Compares complete instance memory, saved CR in r27, final f31 threshold and exact join. Fixtures include signed class boundaries, CR values, distance thresholds and exceptional floats. Later target lookup and dispatch are outside this path claim.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_distance_gate.cpp": sha(source),
            "research/player_combat_zero_target_distance_gate.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_distance_gate.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_distance_gate.elf", "elf_sha256": sha(elf),
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL zero-target distance-gate comparisons")


if __name__ == "__main__":
    main()
