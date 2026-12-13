"""Verify zero-target class threshold selection in func_8004AFAC."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_26, UC_PPC_REG_27, UC_PPC_REG_30, UC_PPC_REG_31,
    UC_PPC_REG_CR, UC_PPC_REG_FPR12, UC_PPC_REG_FPR31, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACZeroTargetClassGatePath"
START, ROUTE = 0x8004C0DC, 0x8004C178
SELF, CURRENT, DESIRED = 0x81330000, 0x81340000, 0x81350000
INPUT, OUTPUT = 0x81E00000, 0x81D00000
FRAME = STACK - 0x90
CANDIDATE_FRAME = 0x81D10000
REPORT = ROOT / "build/research/player-combat-zero-target-class-gate-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def f32(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


def fpr32(bits):
    value = struct.unpack(">d", struct.pack(">Q", bits))[0]
    return struct.unpack(">f", struct.pack(">f", value))[0]


def setup(machine, case, seed, candidate=False):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    target_class, angle_index, current_y, desired_y, scratch, cr4 = case
    rng = random.Random(seed)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">h", instance, 0x132, angle_index)
    cpu.mem_write(SELF, bytes(instance))
    current = bytearray(rng.getrandbits(8) for _ in range(0x20))
    desired = bytearray(rng.getrandbits(8) for _ in range(0x20))
    struct.pack_into(">f", current, 4, current_y)
    struct.pack_into(">f", desired, 4, desired_y)
    cpu.mem_write(CURRENT, bytes(current))
    cpu.mem_write(DESIRED, bytes(desired))
    frame_address = CANDIDATE_FRAME if candidate else FRAME
    stack = bytearray(rng.getrandbits(8) for _ in range(0x120))
    struct.pack_into(">I", stack, 0x78, scratch)
    cpu.mem_write(frame_address, bytes(stack))
    packed = struct.pack(">IIIII", SELF, CURRENT, DESIRED, frame_address, target_class & 0xFFFFFFFF)
    cpu.mem_write(INPUT, packed)
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_3, 0x43300000)
    cpu.reg_write(UC_PPC_REG_26, DESIRED)
    cpu.reg_write(UC_PPC_REG_27, CURRENT)
    cpu.reg_write(UC_PPC_REG_30, target_class & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_CR, 0x2000 if cr4 else 0)
    cpu.reg_write(UC_PPC_REG_FPR12, 0)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_class_gate")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    captured = {"route": None}

    def stop_at_join(cpu, address, size, data):
        if address == ROUTE:
            captured["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)
    rng = random.Random(0xC0DC)
    cases = []
    short_values = (-32768, -1000, -8, -1, 0, 1, 2, 6, 7, 1000, 32767)
    y_pairs = ((0.0, 0.0), (0.0, 6.5), (0.0, 6.5001), (6.5, 0.0),
               (-10.0, 10.0), (float("nan"), 1.0), (float("inf"), 0.0))
    for cls in range(-8, 17):
        for angle in short_values:
            for current_y, desired_y in y_pairs:
                for cr4 in (0, 1):
                    cases.append((cls, angle, current_y, desired_y,
                                  rng.getrandbits(32), cr4))
    for _ in range(2048):
        cls = rng.choice((rng.randrange(-16, 17), -100, 100, 0x7FFFFFFF, -0x80000000))
        angle = rng.randrange(-32768, 32768)
        current_y = f32(struct.unpack(">f", struct.pack(">I", rng.getrandbits(32)))[0])
        desired_y = f32(struct.unpack(">f", struct.pack(">I", rng.getrandbits(32)))[0])
        cases.append((cls, angle, current_y, desired_y, rng.getrandbits(32), rng.randrange(2)))

    for index, case in enumerate(cases):
        seed = 0xC0DC0000 + index
        setup(original, case, seed)
        captured["route"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=192)
        if captured["route"] != ROUTE:
            raise AssertionError({"case": index, "reason": "DOL reached no C178 join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_threshold = fpr32(original.cpu.reg_read(UC_PPC_REG_FPR31))
        expected_scratch = bytes(original.cpu.mem_read(FRAME + 0x78, 4))

        setup(candidate, case, seed, candidate=True)
        candidate.cpu.mem_write(OUTPUT, bytes(12))
        candidate.call(NAME, INPUT, OUTPUT, instruction_budget=192)
        route, actual_threshold, actual_scratch = struct.unpack(">IfI", candidate.cpu.mem_read(OUTPUT, 12))
        actual_scratch_bytes = bytes(candidate.cpu.mem_read(CANDIDATE_FRAME + 0x78, 4))
        if (route, struct.pack(">f", actual_threshold), struct.pack(">f", expected_threshold),
                actual_scratch_bytes) != (ROUTE, struct.pack(">f", expected_threshold),
                struct.pack(">f", expected_threshold), expected_scratch):
            raise AssertionError({"case": index, "input": case,
                "expected_threshold": expected_threshold,
                "actual_threshold": actual_threshold,
                "expected_scratch": expected_scratch.hex(),
                "actual_scratch": actual_scratch_bytes.hex()})

    source = ROOT / "research/player_combat_zero_target_class_gate.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_class_gate.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1, "routes": [hex(ROUTE)],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [],
        "scope": "Covers func_8004AFAC class-specific threshold selection and vertical-separation flag clear from 0x8004C0DC to the C178 join. Exercises every target class from -8 through 16, signed angle boundaries, CR4 states, exact vertical threshold edges, NaNs/infinities, and randomized values. Compares selected f31 threshold, stack flag at SP+0x78, and exact join; later CR4, distance, and lookup logic is outside scope.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_class_gate.cpp": sha(source),
            "research/player_combat_zero_target_class_gate.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_class_gate.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_class_gate.elf", "elf_sha256": sha(elf),
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL zero-target class-gate comparisons")


if __name__ == "__main__":
    main()
