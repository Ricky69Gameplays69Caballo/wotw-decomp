"""Verify the C454 flag/countdown branches through the C4E0 helper call."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_22,
    UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_CR, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACC454CountdownPath"
START, ROUTE = 0x8004C454, 0x8004C4E0
SELF, INPUT, OUTPUT = 0x81330000, 0x81E00000, 0x81D00000
REPORT = ROOT / "build/research/player-combat-zero-target-c454-countdown-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    fps, r22, r29, countdown_bits, cr3_equal = case
    instance = bytearray(random.Random(0xC454).getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", instance, 0x2C8, countdown_bits)
    cpu.mem_write(SELF, bytes(instance))
    cpu.mem_write(INPUT, struct.pack(">IIII", SELF, r22, r29, int(cr3_equal)))
    cpu.mem_write(0x800FC960, struct.pack(">I", fps & 0xFFFFFFFF))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_22, r22)
    cpu.reg_write(UC_PPC_REG_28, 0xCAFE1234)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_CR, 0x00020000 if cr3_equal else 0x00040000)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_c454_countdown_path")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    reached = {"route": False}

    def stop_at_join(cpu, address, size, data):
        if address == ROUTE:
            reached["route"] = True
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)
    rng = random.Random(0x454)
    cases = []
    float_bits = (0xFF800000, 0xC1200000, 0x80000000, 0, 0x3A83126F,
                  0x3F800000, 0x7F800000, 0x7FC00000, 0x7FA00001)
    for fps in (0, 1, 2, 30, 60, 255, 0xFFFFFFFF):
        for r22 in (0, 4, 8, 10, 12, 14, 0x40, 0x7F, 0xFFFFFFFF):
            for cr3_equal in (False, True):
                for bits in float_bits:
                    cases.append((fps, r22, rng.getrandbits(32), bits, cr3_equal))
    for _ in range(1024):
        cases.append((rng.choice((0, 1, 30, 60, 255, 0xFFFFFFFF, rng.getrandbits(32))),
            rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32), bool(rng.randrange(2))))

    for index, case in enumerate(cases):
        setup(original, case)
        reached["route"] = False
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=120)
        if not reached["route"]:
            raise AssertionError({"case": index, "input": case, "pc":
                hex(original.cpu.reg_read(UC_PPC_REG_PC)), "reason": "DOL missed C4E0"})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        expected_cr3 = original.cpu.reg_read(UC_PPC_REG_CR) & 0x000F0000

        setup(candidate, case)
        candidate.cpu.mem_write(OUTPUT, bytes(8))
        for register in range(32):
            candidate.cpu.reg_write(UC_PPC_REG_0 + register, 0)
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_CR, 0x00020000 if case[4] else 0x00040000)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 4, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=120)
        route, actual_r29 = struct.unpack(">II", candidate.cpu.mem_read(OUTPUT, 8))
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_cr3 = candidate.cpu.reg_read(UC_PPC_REG_CR) & 0x000F0000
        if route != ROUTE or actual_r29 != expected_r29 or actual_self != expected_self or actual_cr3 != expected_cr3:
            raise AssertionError({"case": index, "input": case, "route": hex(route),
                "expected_r29": hex(expected_r29), "actual_r29": hex(actual_r29),
                "self_diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:12],
                "expected_cr3": hex(expected_cr3), "actual_cr3": hex(actual_cr3)})

    source = ROOT / "research/player_combat_zero_target_c454_countdown_path.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_c454_countdown_path.ld"
    report = {"status": "passed", "name": NAME, "address": START, "cases": len(cases),
        "dol_sha1": dol.sha1, "routes": [hex(ROUTE)],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [],
        "scope": "Covers the CR3 reset, r22 bit-4 bypass, ordered countdown threshold, FPS-scaled decrement, r29 flag and C4E0 join; compares full instance memory and exact CR3 field.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_c454_countdown_path.cpp": sha(source),
            "research/player_combat_zero_target_c454_countdown_path.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_c454_countdown.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_c454_countdown_path.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL C454 countdown-path comparisons")


if __name__ == "__main__":
    main()
