"""Differentially verify the zero-target timer normalization in func_8004AFAC."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_8,
    UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
    UC_PPC_REG_FPR11)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACZeroTargetTimerPath"
START = 0x8004C0A8
ROUTE = 0x8004C0DC
SELF, INPUT = 0x81330000, 0x81E00000
FRAME = STACK - 0x90
FPS_GLOBAL = 0x800FC960
STEP_GLOBAL = 0x800F4B20
REPORT = ROOT / "build/research/player-combat-zero-target-timer-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def as_fpr(value):
    rounded = struct.unpack(">f", struct.pack(">f", value))[0]
    return struct.unpack(">Q", struct.pack(">d", rounded))[0]


def setup(machine, case, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    fps, timer = case
    instance = bytearray(random.Random(seed).getrandbits(8) for _ in range(0x400))
    struct.pack_into(">f", instance, 0x1C, timer)
    struct.pack_into(">h", instance, 0x18, 0x1234)
    struct.pack_into(">f", instance, 0x34, 99.0)
    cpu.mem_write(SELF, bytes(instance))
    cpu.mem_write(FPS_GLOBAL, struct.pack(">I", fps & 0xFFFFFFFF))
    cpu.mem_write(INPUT, struct.pack(">I", SELF))
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_8, 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_FPR11, as_fpr(float(fps & 0xFFFFFFFF)))
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_timer_path")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    captured = {"route": None}

    def stop_at_join(cpu, address, size, data):
        if address == ROUTE:
            captured["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)
    rng = random.Random(0xC0A8)
    timer_bits = [0x00000000, 0x80000000, 0x00000001, 0x80000001,
                  0x3F800000, 0xBF800000, 0x7F800000, 0xFF800000,
                  0x7FC00000, 0x7F800001]
    cases = []
    for fps in (0, 1, 2, 30, 60, 255, 0xFFFFFFFF):
        for bits in timer_bits:
            cases.append((fps, struct.unpack(">f", struct.pack(">I", bits))[0]))
        for timer in (-100.0, -1.0, -0.0001, 0.0001, 1.0, 100.0):
            cases.append((fps, timer))
    for _ in range(1024):
        fps = rng.choice((0, 1, 30, 60, 255, 0xFFFFFFFF, rng.getrandbits(32)))
        timer = struct.unpack(">f", struct.pack(">I", rng.getrandbits(32)))[0]
        cases.append((fps, timer))

    for index, case in enumerate(cases):
        setup(original, case, 0xC0A80000 + index)
        captured["route"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=96)
        if captured["route"] != ROUTE:
            raise AssertionError({"case": index, "reason": "DOL did not reach C0DC",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected = bytes(original.cpu.mem_read(SELF, 0x400))

        setup(candidate, case, 0xC0A80000 + index)
        candidate.cpu.mem_write(0x81D00000, bytes(4))
        candidate.call(NAME, INPUT, 0x81D00000, instruction_budget=128)
        route = struct.unpack(">I", candidate.cpu.mem_read(0x81D00000, 4))[0]
        actual = bytes(candidate.cpu.mem_read(SELF, 0x400))
        if route != ROUTE or actual != expected:
            diffs = [i for i, (a, b) in enumerate(zip(expected, actual)) if a != b]
            raise AssertionError({"case": index, "input": case,
                "expected_route": hex(ROUTE), "actual_route": hex(route),
                "memory_diffs": diffs[:24]})

    source = ROOT / "research/player_combat_zero_target_timer_path.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_timer_path.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1, "routes": [hex(ROUTE)],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [],
        "scope": "Covers the zero-target countdown normalization at 0x8004C0A8-0x8004C0DC. The entry assumes r8=-1 and f11 contains FPS rounded to single precision, as established by the enclosing func_8004AFAC path. Compares all 0x400 instance bytes and the exact join; fixtures include FPS boundaries and positive, nonpositive, infinite, subnormal and NaN timer values.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_timer_path.cpp": sha(source),
            "research/player_combat_zero_target_timer_path.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_timer.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_timer_path.elf", "elf_sha256": sha(elf),
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL zero-target timer comparisons")


if __name__ == "__main__":
    main()
