"""Verify func_8004AFAC's target-distance refresh timer path."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_26,
                               UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACTargetDistanceRefreshPath"
START, END_IDLE, END_ACTIVE = 0x8004B94C, 0x8004B9E8, 0x8004BACC
SELF, OWNER_POSITION, OUTPUT = 0x81330000, 0x81610000, 0x81E00000
FRAME = STACK - 0x100
REPORT = ROOT / "build/research/player-combat-target-distance-refresh-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def f32bits(value):
    return int.from_bytes(struct.pack(">f", value), "big")


def reset(machine, case_num, timer_bits, owner_bits, target_bits, fps, flags):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(0xB94C + case_num)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    self_data[0x44:0x48] = struct.pack(">I", timer_bits)
    cpu.mem_write(SELF, bytes(self_data))
    cpu.mem_write(OWNER_POSITION, struct.pack(">3I", *owner_bits))
    frame = bytearray(rng.getrandbits(8) for _ in range(0x200))
    frame[0x38:0x44] = struct.pack(">3I", *target_bits)
    cpu.mem_write(FRAME, bytes(frame))
    cpu.mem_write(0x800FC960, struct.pack(">I", fps))
    cpu.mem_write(OUTPUT, bytes([0x5A]) * 0x20)
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_26, OWNER_POSITION)
    cpu.reg_write(UC_PPC_REG_28, 0x19)
    cpu.reg_write(UC_PPC_REG_29, flags)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    observed_route = {"value": None}

    def stop_at_end(cpu, address, size, data):
        if address in (END_IDLE, END_ACTIVE):
            observed_route["value"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_end, begin=END_IDLE, end=END_ACTIVE)

    rng = random.Random(0xB94C0A)
    cases = []
    for fps in (30, 50, 60, 120):
        delta_bits = f32bits(1.0 / fps)
        for timer_bits in (0x00000000, 0x80000000, 0xBF800000,
                           delta_bits - 1, delta_bits, delta_bits + 1,
                           f32bits(0.0001), f32bits(0.5)):
            owner = tuple(f32bits(rng.uniform(-50.0, 50.0)) for _ in range(3))
            target = tuple(f32bits(rng.uniform(-50.0, 50.0)) for _ in range(3))
            cases.append((timer_bits, owner, target, fps, rng.getrandbits(32)))
    for _ in range(320):
        fps = rng.choice((24, 30, 50, 60, 120, 144))
        timer = rng.choice((rng.uniform(-1.0, 0.0), rng.uniform(0.00001, 0.02),
                            rng.uniform(0.02, 5.0)))
        owner = tuple(f32bits(rng.uniform(-100.0, 100.0)) for _ in range(3))
        target = tuple(f32bits(rng.uniform(-100.0, 100.0)) for _ in range(3))
        cases.append((f32bits(timer), owner, target, fps, rng.getrandbits(32)))

    for case_num, (timer_bits, owner_bits, target_bits, fps, flags) in enumerate(cases):
        reset(original, case_num, timer_bits, owner_bits, target_bits, fps, flags)
        observed_route["value"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=300)
        route = observed_route["value"]
        if route is None:
            raise AssertionError({"case": case_num, "stage": "original end route",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_timer = bytes(original.cpu.mem_read(SELF + 0x44, 4))
        expected_displacement = bytes(original.cpu.mem_read(FRAME + 8, 12))
        expected_flags = original.cpu.reg_read(UC_PPC_REG_29)

        reset(candidate, case_num, timer_bits, owner_bits, target_bits, fps, flags)
        actual_route = candidate.call(NAME, SELF, OWNER_POSITION, FRAME, fps, flags, OUTPUT)
        actual_flags = struct.unpack(">I", candidate.cpu.mem_read(OUTPUT, 4))[0]
        actual_timer = bytes(candidate.cpu.mem_read(SELF + 0x44, 4))
        actual_displacement = bytes(candidate.cpu.mem_read(FRAME + 8, 12))
        if (route, expected_flags, expected_timer, expected_displacement) != (
                actual_route, actual_flags, actual_timer, actual_displacement):
            raise AssertionError({"case": case_num,
                                  "input": (hex(timer_bits), fps, hex(flags)),
                                  "expected": (hex(route), hex(expected_flags), expected_timer.hex(), expected_displacement.hex()),
                                  "actual": (hex(actual_route), hex(actual_flags), actual_timer.hex(), actual_displacement.hex())})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_target_distance_refresh.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases)} pristine-DOL comparisons from 0x{START:08X}; compares horizontal target displacement, positive refresh-timer decay by 1/FPS, expiry flag bit 1, and branch destination 0x{END_IDLE:08X} or 0x{END_ACTIVE:08X}. Inputs are finite, with threshold neighbors and randomized vectors."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
