"""Compare func_8004AFAC's owner-state classification store with the DOL."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "Func8004AFACOwnerStateFlagPath"
START, END = 0x8004B208, 0x8004B238
SELF, OWNER = 0x81330000, 0x81340000
REPORT = ROOT / "build/research/player-combat-owner-state-flag-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, state, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(SELF, bytes(rng.getrandbits(8) for _ in range(0x400)))
    cpu.mem_write(OWNER, bytes(rng.getrandbits(8) for _ in range(0xB400)))
    cpu.mem_write(SELF + 0x64, struct.pack(">I", OWNER))
    cpu.mem_write(OWNER + 0x8740, bytes((state,)))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_31, SELF)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    rng = random.Random(0x4B208)
    states = list(range(256)) + [rng.randrange(256) for _ in range(256)]

    for index, state in enumerate(states):
        fixture(original, state, 0x4B208 + index)
        fixture(candidate, state, 0x4B208 + index)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=200)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_owner = bytes(original.cpu.mem_read(OWNER, 0xB400))

        candidate.call(NAME, SELF)
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_owner = bytes(candidate.cpu.mem_read(OWNER, 0xB400))
        if (expected_self, expected_owner) != (actual_self, actual_owner):
            raise AssertionError({"case": index, "owner_state": state,
                                  "expected_flag": hex(struct.unpack(">I", expected_self[0xA8:0xAC])[0]),
                                  "actual_flag": hex(struct.unpack(">I", actual_self[0xA8:0xAC])[0]),
                                  "owner_equal": expected_owner == actual_owner})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(states),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_owner_state_flag.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(states):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; covers every owner state byte, randomized repeats, the 12-14 and 0x48 accepted states, and the 32-bit instance+0xA8 store. Compares the full 0x400-byte instance and 0xB400-byte owner. Later target-search logic is outside this path claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(states), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
