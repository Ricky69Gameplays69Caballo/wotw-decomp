"""Differentially compare the mode/state mask block with pristine DOL code."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_23,
                               UC_PPC_REG_24, UC_PPC_REG_25, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "FilterInvalidInputsModeStateMaskPath"
START, END = 0x800385B0, 0x800388EC
SELF, OWNER, INFO = 0x81330000, 0x81340000, 0x81360000
REPORT = ROOT / "build/research/player-input-mode-state-mask-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, args):
    state, high, low, flags, mode, owner_mode, character, invulnerable, proximity, gate = args
    cpu = machine.cpu
    cpu.mem_write(SELF, bytes(0x1000))
    cpu.mem_write(OWNER, bytes(0xB400))
    cpu.mem_write(INFO, bytes(8))
    cpu.mem_write(SELF + 0x834, struct.pack(">I", OWNER))
    cpu.mem_write(SELF + 0x84C, struct.pack(">I", INFO))
    cpu.mem_write(SELF + 0x7E04, bytes((state,)))
    cpu.mem_write(SELF + 0x7DFC, struct.pack(">I", flags))
    cpu.mem_write(INFO + 3, bytes((character,)))
    cpu.mem_write(OWNER + 0x87AF, bytes((mode,)))
    cpu.mem_write(OWNER + 0x87AE, bytes((owner_mode,)))
    cpu.mem_write(OWNER + 0xB3EC, bytes((invulnerable,)))
    cpu.mem_write(OWNER + 0x87AC, bytes((proximity,)))
    cpu.mem_write(OWNER + 0x87A8, struct.pack(">I", gate))
    cpu.reg_write(UC_PPC_REG_23, high)
    cpu.reg_write(UC_PPC_REG_24, low)
    cpu.reg_write(UC_PPC_REG_25, OWNER)
    cpu.reg_write(UC_PPC_REG_31, SELF)


def run_original(machine, args):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    fixture(machine, args)
    cpu.ctl_flush_tb()
    cpu.emu_start(START, STOP, count=2000)
    if cpu.reg_read(UC_PPC_REG_PC) != END:
        raise AssertionError(f"original stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_input_candidates")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_segment": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    original.cpu.hook_add(UC_HOOK_CODE, lambda uc, pc, size, user: uc.emu_stop() if pc == END else None)
    rng = random.Random(0x385B0)
    cases = 0
    modes = (0, 1, 2, 3, 4, 5, 7, 99, 255)
    for state in range(256):
        for mode in modes:
            for owner_mode, character, invulnerable, gate, proximity in (
                    (0, 2, 0, 0, 0), (0, 9, 0, 1, 99), (0, 9, 1, 0, 0), (99, 2, 1, 1, 99)):
                high, low = rng.getrandbits(32), rng.getrandbits(32)
                args = (state, high, low, rng.getrandbits(32), mode, owner_mode,
                        character, invulnerable, proximity, gate)
                run_original(original, args)
                fixture(candidate, args)
                candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
                candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
                candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
                candidate.call(NAME, SELF, 0, high, low)
                expected = (original.cpu.reg_read(UC_PPC_REG_23), original.cpu.reg_read(UC_PPC_REG_24))
                actual = (candidate.cpu.reg_read(UC_PPC_REG_3), candidate.cpu.reg_read(UC_PPC_REG_4))
                if expected != actual:
                    raise AssertionError({"args": args, "expected": expected, "actual": actual})
                for offset, size in ((0x7DFC, 4),):
                    if bytes(original.cpu.mem_read(SELF + offset, size)) != bytes(candidate.cpu.mem_read(SELF + offset, size)):
                        raise AssertionError({"args": args, "self_offset": hex(offset)})
                cases += 1
    source = ROOT / "research/player_input_candidates.cpp"
    script = ROOT / "research/player_input_candidates.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path), "research/player_input_candidates.cpp": sha(source),
                          "research/player_input_candidates.ld": sha(script),
                          "tools/verify_player_input_mode_state_mask_path.py": sha(Path(__file__))},
        "elf_path": "build/research/player_input_candidates.elf", "elf_sha256": sha(elf),
        "per_function": {NAME: cases}, "compile_commands": commands,
        "scope": f"{cases:,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; verifies character/mode/state masks, table-gated state flags, owner gates, proximity masking, both output words, and modified animation flags."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": cases, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
