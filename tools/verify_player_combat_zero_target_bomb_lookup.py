"""Verify zero-target property lookup and IsObjectABomb integration."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_26, UC_PPC_REG_27, UC_PPC_REG_28, UC_PPC_REG_29,
    UC_PPC_REG_30, UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACZeroTargetBombLookupPath"
START, ROUTE, CLASSIFIER = 0x8004C1BC, 0x8004C1EC, 0x80031F18
SELF, INPUT, OUTPUT = 0x81330000, 0x81E00000, 0x81D00000
FRAME = STACK - 0x90
GAME_GLOBAL, GAME, MATCH, TABLE, SUB = 0x801A5B44, 0x81600000, 0x81610000, 0x81700000, 0x81800000
TABLE_POINTER_SLOT = GAME + 0x2D87C
REPORT = ROOT / "build/research/player-combat-zero-target-bomb-lookup-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    arena, subtype, object_index, timer, target_class = case
    rng = random.Random(seed)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">f", instance, 0x1C, timer)
    cpu.mem_write(SELF, bytes(instance))

    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(TABLE_POINTER_SLOT, struct.pack(">I", TABLE))
    cpu.mem_write(GAME + 0x518, struct.pack(">I", MATCH))
    cpu.mem_write(MATCH + 0x5BD, bytes([arena]))
    property = TABLE + object_index * 0x1BB0 + 0x22AC
    cpu.mem_write(property + 0x1B94, struct.pack(">I", SUB))
    cpu.mem_write(SUB + 0x85, bytes([subtype]))
    cpu.mem_write(INPUT, struct.pack(">II", SELF, object_index))

    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_4, object_index * 0x1BB0)
    cpu.reg_write(UC_PPC_REG_26, 0x13572468)
    cpu.reg_write(UC_PPC_REG_27, 0x24681357)
    cpu.reg_write(UC_PPC_REG_28, 0xAABBCCDD)
    cpu.reg_write(UC_PPC_REG_29, 0x12345678)
    cpu.reg_write(UC_PPC_REG_30, target_class & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_bomb_lookup_path")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    captured = {"route": None}

    def stop_at_join(cpu, address, size, data):
        if address == ROUTE:
            captured["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)
    rng = random.Random(0xC1BC)
    cases = []
    for arena in range(256):
        for subtype in (0, 2, 3, 6, 255):
            cases.append((arena, subtype, rng.randrange(32),
                          rng.choice((-1.0, 0.0, 1.0, 90.0)), rng.randrange(256)))
    for arena, subtype in ((3, 0), (9, 3), (7, 6), (12, 2), (3, 1), (9, 2), (7, 3), (12, 6)):
        for index in range(8):
            cases.append((arena, subtype, index,
                          rng.choice((-1.0, 0.0, 1.0, float("nan"))), rng.randrange(256)))
    for _ in range(512):
        cases.append((rng.randrange(256), rng.randrange(256), rng.randrange(32),
                      struct.unpack(">f", struct.pack(">I", rng.getrandbits(32)))[0],
                      rng.randrange(256)))

    for index, case in enumerate(cases):
        seed = 0xC1BC0000 + index
        setup(original, case, seed)
        captured["route"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=4096)
        if captured["route"] != ROUTE:
            raise AssertionError({"case": index, "reason": "DOL did not reach C1EC",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_result = original.cpu.reg_read(UC_PPC_REG_3)
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))

        setup(candidate, case, seed)
        candidate.cpu.mem_write(OUTPUT, bytes(8))
        candidate.call(NAME, INPUT, OUTPUT, instruction_budget=4096)
        route, actual_result = struct.unpack(">II", candidate.cpu.mem_read(OUTPUT, 8))
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        if route != ROUTE or actual_result != expected_result or actual_self != expected_self:
            diffs = [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b]
            raise AssertionError({"case": index, "input": case,
                "expected_result": expected_result, "actual_result": actual_result,
                "expected_route": hex(ROUTE), "actual_route": hex(route),
                "self_diffs": diffs[:24]})

    source = ROOT / "research/player_combat_zero_target_bomb_lookup_path.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_bomb_lookup_path.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1, "routes": [hex(ROUTE)],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [{"name": "IsObjectABomb__12CEnvironmentP6OBJECT",
            "address": f"0x{CLASSIFIER:08X}",
            "treatment": "pristine-DOL dependency, independently verified in tools/verify_player.py"}],
        "scope": "Covers zero-target property-table address construction at 0x8004C1BC, the independently verified IsObjectABomb call at 0x80031F18, and conditional sentinel timer store through C1EC. Tests every arena byte against representative classifier subtypes, all classifier hit pairs, varied object indices, and randomized values. Compares full affected player instance, helper result, and exact continuation.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_bomb_lookup_path.cpp": sha(source),
            "research/player_combat_zero_target_bomb_lookup_path.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_bomb_lookup.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_bomb_lookup_path.elf", "elf_sha256": sha(elf),
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL zero-target property lookup comparisons")


if __name__ == "__main__":
    main()
