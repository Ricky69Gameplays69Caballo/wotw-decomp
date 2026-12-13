"""Verify func_8004AFAC's conditional distance-baseline copy."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_9,
                               UC_PPC_REG_19, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "Func8004AFACDistanceBaselinePath"
START, END = 0x8004B488, 0x8004B4B8
SELF, OWNER = 0x81330000, 0x81340000
REPORT = ROOT / "build/research/player-combat-distance-baseline-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, count, player_id, selected_player, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(SELF, bytes(rng.getrandbits(8) for _ in range(0x400)))
    cpu.mem_write(OWNER, bytes(rng.getrandbits(8) for _ in range(0xB400)))
    cpu.mem_write(OWNER + 0xB392, bytes((count,)))
    cpu.mem_write(OWNER + 0xB394, struct.pack(">I", player_id))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_9, OWNER)
    cpu.reg_write(UC_PPC_REG_19, selected_player)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    def stop_at_join(cpu, address, size, user):
        if address == 0x8004B4CC:
            cpu.reg_write(UC_PPC_REG_PC, END)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)
    rng = random.Random(0xB488)
    cases = []
    for index in range(512):
        count = index % 256 if index < 256 else rng.randrange(256)
        player_id = rng.choice((0, 1, 2, 0x63, 0xFFFFFFFF, rng.getrandbits(32)))
        selector = player_id if index % 4 == 0 else rng.getrandbits(32)
        cases.append((count, player_id, selector, 0xB488 + index))

    for index, case in enumerate(cases):
        count, player_id, selector, seed = case
        fixture(original, *case)
        fixture(candidate, *case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=200)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_owner = bytes(original.cpu.mem_read(OWNER, 0xB400))

        actual_ret = candidate.call(NAME, SELF, OWNER, selector)
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_owner = bytes(candidate.cpu.mem_read(OWNER, 0xB400))
        if (expected_self, expected_owner) != (actual_self, actual_owner):
            raise AssertionError({"case": index, "count": count, "player_id": hex(player_id),
                                  "selector": hex(selector),
                                  "expected_distance": expected_self[0x90:0x94].hex(),
                                  "actual_distance": actual_self[0x90:0x94].hex(),
                                  "owner_equal": expected_owner == actual_owner,
                                  "candidate_return": actual_ret})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_distance_baseline.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; compares the full instance and owner state. Covers every player-count byte, matching/nonmatching/zero IDs, and randomized baseline-distance values.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
