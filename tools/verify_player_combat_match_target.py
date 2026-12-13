"""Compare func_8004AFAC's match-state target-latch update with the DOL."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "Func8004AFACMatchTargetLatchPath"
START, END = 0x8004B19C, 0x8004B208
SELF, OWNER = 0x81330000, 0x81340000
GAME, MATCH = 0x81000000, 0x81100000
PLAYER_STATES = (0x81200000, 0x81210000, 0x81220000, 0x81230000)
GAME_GLOBAL = 0x801A5B44
REPORT = ROOT / "build/research/player-combat-match-target-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fbits(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]


def fixture(machine, args):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    (global_state, speed_bits, threshold_bits, player_index, player_flags) = args
    cpu.mem_write(SELF, bytes(0x400))
    cpu.mem_write(OWNER, bytes(0xB400))
    cpu.mem_write(GAME, bytes(0x2E000))
    cpu.mem_write(MATCH, bytes(0x700))
    for address in PLAYER_STATES:
        cpu.mem_write(address, bytes(0xB400))
    cpu.mem_write(SELF + 0x64, struct.pack(">I", OWNER))
    cpu.mem_write(SELF + 0x2D8, struct.pack(">I", speed_bits))
    cpu.mem_write(SELF + 0x2DC, struct.pack(">I", 0xA5A5A5A5))
    cpu.mem_write(OWNER + 0x87E0, struct.pack(">I", threshold_bits))
    cpu.mem_write(OWNER + 0xB380, bytes((player_index,)))
    cpu.mem_write(MATCH + 0x5CC, struct.pack(">I", global_state))
    cpu.mem_write(GAME + 0x518, struct.pack(">I", MATCH))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    for index, address in enumerate(PLAYER_STATES):
        cpu.mem_write(GAME + 0x2D540 + index * 0x38, struct.pack(">I", address))
        cpu.mem_write(address + 0xB3EC, bytes((player_flags if index == player_index else 0xFF,)))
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

    rng = random.Random(0x4B19C)
    cases = []
    boundary = (-2.0, -1.0, -0.0, 0.0, 1e-7, 0.5, 1.0, 2.0)
    for i in range(1024):
        if i < 256:
            speed = fbits(boundary[i % len(boundary)])
            threshold = fbits(boundary[(i // 2 + 3) % len(boundary)])
        else:
            speed, threshold = rng.getrandbits(32), rng.getrandbits(32)
        cases.append((i % 2, speed, threshold, i % len(PLAYER_STATES),
                      (0, 1, 2, 0x80, 0xFF)[i % 5]))

    for index, args in enumerate(cases):
        fixture(original, args)
        fixture(candidate, args)
        original.cpu.ctl_flush_tb()
        try:
            original.cpu.emu_start(START, END, count=500)
        except Exception as error:
            raise AssertionError({"case": index, "args": args,
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC)),
                                  "r31": hex(original.cpu.reg_read(UC_PPC_REG_31)),
                                  "r10": hex(original.cpu.reg_read(UC_PPC_REG_0 + 10)),
                                  "r11": hex(original.cpu.reg_read(UC_PPC_REG_0 + 11))}) from error
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_owner = bytes(original.cpu.mem_read(OWNER, 0xB400))
        expected_game = bytes(original.cpu.mem_read(GAME, 0x2E000))
        expected_match = bytes(original.cpu.mem_read(MATCH, 0x700))
        expected_states = tuple(bytes(original.cpu.mem_read(address, 0xB400))
                                for address in PLAYER_STATES)

        candidate.call(NAME, SELF)
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_owner = bytes(candidate.cpu.mem_read(OWNER, 0xB400))
        actual_game = bytes(candidate.cpu.mem_read(GAME, 0x2E000))
        actual_match = bytes(candidate.cpu.mem_read(MATCH, 0x700))
        actual_states = tuple(bytes(candidate.cpu.mem_read(address, 0xB400))
                              for address in PLAYER_STATES)
        if (expected_self, expected_owner, expected_game, expected_match, expected_states) != (
                actual_self, actual_owner, actual_game, actual_match, actual_states):
            raise AssertionError({"case": index, "args": args,
                                  "expected_latch": hex(struct.unpack(">I", expected_self[0x2DC:0x2E0])[0]),
                                  "actual_latch": hex(struct.unpack(">I", actual_self[0x2DC:0x2E0])[0]),
                                  "self_equal": expected_self == actual_self,
                                  "owner_equal": expected_owner == actual_owner,
                                  "game_equal": expected_game == actual_game,
                                  "match_equal": expected_match == actual_match,
                                  "states_equal": expected_states == actual_states})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_match_target.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; compares the latch word, instance, owner, game-global match state and four per-player state objects. Covers disabled/enabled global state, threshold boundaries, randomized float bit patterns, all player indices, and state flags. The subsequent collision/target selection branches are outside this path claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
