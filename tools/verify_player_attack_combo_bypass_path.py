"""Exhaustively verify the attack-chain bypass gate against DoesAttackConnect."""
import hashlib
import json
import random
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_13, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "PlayerAttackComboBypassPath"
START, END = 0x80036B88, 0x80036BD0
ANIM, SDA = 0x81300000, 0x802613A0
REPORT = ROOT / "build/research/player-attack-combo-bypass-path-verification.json"
SOURCE = ROOT / "research/player_attack_bypass_path.cpp"
LINKER_SCRIPT = ROOT / "research/player_attack_bypass_path.ld"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, previous, current, flags):
    cpu = machine.cpu
    cpu.mem_write(ANIM, bytes([0xA5]) * 0x1000)
    cpu.mem_write(ANIM + 0x92B, bytes((previous, current)))
    cpu.mem_write(ANIM + 0x7DFC, flags.to_bytes(4, "big"))
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def run_original(machine):
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_31, ANIM)
    cpu.ctl_flush_tb()
    cpu.emu_start(START, END, count=100)
    pc = cpu.reg_read(UC_PPC_REG_PC)
    if pc != END:
        raise AssertionError(f"original gate stopped at {pc:#x}")
    return cpu.reg_read(UC_PPC_REG_4)


def run_candidate(machine):
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_3, ANIM)
    cpu.emu_start(machine.symbols[NAME], STOP, count=100)
    pc = cpu.reg_read(UC_PPC_REG_PC)
    if pc != STOP:
        raise AssertionError(f"candidate gate stopped at {pc:#x}")
    return cpu.reg_read(UC_PPC_REG_3)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_attack_bypass_path")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    cases = 0

    # Every byte pair is checked with the combo blocker clear.
    for previous in range(256):
        for current in range(256):
            setup(original, previous, current, 0)
            setup(candidate, previous, current, 0)
            result_original = run_original(original)
            memory_original = bytes(original.cpu.mem_read(ANIM, 0x1000))
            result_candidate = run_candidate(candidate)
            memory_candidate = bytes(candidate.cpu.mem_read(ANIM, 0x1000))
            expected = int((previous, current) in ((0, 1), (1, 2)))
            if (result_original != result_candidate or result_original != expected or
                    memory_original != memory_candidate):
                raise AssertionError({"previous": previous, "current": current,
                                      "original": result_original,
                                      "candidate": result_candidate,
                                      "expected": expected})
            cases += 1

    # Exercise the blocking bit across all-byte values and the two match pairs.
    rng = random.Random(0x36B88)
    blocked_cases = [(0, 1), (1, 2), (0, 0), (1, 1), (255, 2), (2, 255)]
    blocked_cases.extend((rng.randrange(256), rng.randrange(256)) for _ in range(250))
    for index, (previous, current) in enumerate(blocked_cases):
        flags = 0x200 | (rng.getrandbits(32) & ~0x200)
        setup(original, previous, current, flags)
        setup(candidate, previous, current, flags)
        result_original = run_original(original)
        memory_original = bytes(original.cpu.mem_read(ANIM, 0x1000))
        result_candidate = run_candidate(candidate)
        memory_candidate = bytes(candidate.cpu.mem_read(ANIM, 0x1000))
        if (result_original != result_candidate or result_original != 0 or
                memory_original != memory_candidate):
            raise AssertionError({"blocked_case": index, "previous": previous,
                                  "current": current, "flags": hex(flags),
                                  "original": result_original,
                                  "candidate": result_candidate})
        cases += 1

    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": cases,
        "original_path": {"start": START, "end": END},
        "candidate_symbol": NAME,
        "source_sha256": {
            "baserom.dol": sha(dol_path),
            "research/player_attack_bypass_path.cpp": sha(SOURCE),
            "research/player_attack_bypass_path.ld": sha(LINKER_SCRIPT),
            "tools/verify_player_attack_combo_bypass_path.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/player_attack_bypass_path.elf",
        "elf_sha256": sha(elf), "compile_commands": commands,
        "scope": f"{cases} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; exhaustive 256x256 previous/current attack byte pairs with blocker clear, plus {len(blocked_cases)} blocker-set cases including both combo pairs; compares original r4 with candidate result and verifies actor memory is unchanged.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
