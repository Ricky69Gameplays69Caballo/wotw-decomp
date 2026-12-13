"""Verify the C418 stack flag gate through the C454 continuation."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_22,
    UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_CR, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACC418StackGatePath"
START, ROUTE = 0x8004C418, 0x8004C454
INPUT, OUTPUT = 0x81E00000, 0x81D00000
FRAME = STACK - 0x100
CR3_MASK = 0x000F0000
REPORT = ROOT / "build/research/player-combat-zero-target-c418-stack-gate-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case, candidate=False):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    r22, stack_value, r28, r29, cr3 = case
    frame = bytearray(0x120)
    struct.pack_into(">I", frame, 0x80, stack_value)
    cpu.mem_write(FRAME, bytes(frame))
    cpu.mem_write(INPUT, struct.pack(">IIII", r22, stack_value, r28, r29))
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_22, r22)
    cpu.reg_write(UC_PPC_REG_28, r28)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_CR, (cr3 & 0xF) << 16)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_c418_stack_gate")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    reached = {"route": False}

    def stop_at_join(cpu, address, size, data):
        if address == ROUTE:
            reached["route"] = True
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)
    rng = random.Random(0xC418)
    cases = []
    for r22 in range(16):
        for stack_value in (0, 1, 0xFFFFFFFF):
            for cr3 in range(16):
                cases.append((r22, stack_value, rng.getrandbits(32), rng.getrandbits(32), cr3))
    for _ in range(1024):
        cases.append((rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32),
                      rng.getrandbits(32), rng.randrange(16)))

    for index, case in enumerate(cases):
        setup(original, case)
        reached["route"] = False
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=96)
        if not reached["route"]:
            raise AssertionError({"case": index, "input": case, "pc":
                hex(original.cpu.reg_read(UC_PPC_REG_PC)), "reason": "DOL missed C454"})
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        expected_cr3 = original.cpu.reg_read(UC_PPC_REG_CR) & CR3_MASK

        setup(candidate, case, candidate=True)
        for register in range(32):
            candidate.cpu.reg_write(UC_PPC_REG_0 + register, 0)
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_CR, (case[4] & 0xF) << 16)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 4, OUTPUT)
        candidate.cpu.mem_write(OUTPUT, bytes(12))
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=96)
        route, actual_r28, actual_r29 = struct.unpack(">III", candidate.cpu.mem_read(OUTPUT, 12))
        actual_cr3 = candidate.cpu.reg_read(UC_PPC_REG_CR) & CR3_MASK
        if (route != ROUTE or actual_r28 != expected_r28 or actual_r29 != expected_r29 or
                actual_cr3 != expected_cr3):
            raise AssertionError({"case": index, "input": case, "route": hex(route),
                "expected_r28": hex(expected_r28), "actual_r28": hex(actual_r28),
                "expected_r29": hex(expected_r29), "actual_r29": hex(actual_r29),
                "expected_cr3": hex(expected_cr3), "actual_cr3": hex(actual_cr3)})

    source = ROOT / "research/player_combat_zero_target_c418_stack_gate.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_c418_stack_gate.ld"
    report = {"status": "passed", "name": NAME, "address": START, "cases": len(cases),
        "dol_sha1": dol.sha1, "routes": [hex(ROUTE)],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [],
        "scope": "Covers C418 test of r22 mask 0xA, stack word at SP+0x80, conditional r29 bits 0x00100000 and 4, preserved r28 and CR3, through the C454 branch boundary.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_c418_stack_gate.cpp": sha(source),
            "research/player_combat_zero_target_c418_stack_gate.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_c418_stack_gate.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_c418_stack_gate.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL C418 stack-gate comparisons")


if __name__ == "__main__":
    main()
