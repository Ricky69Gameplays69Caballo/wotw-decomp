"""Differentially verify func_8004AFAC's environment-box selection slice."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_25,
                               UC_PPC_REG_26, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "Func8004AFACEnvironmentBoxSelectionPath"
START, END = 0x8004B320, 0x8004B41C
SELF, OWNER, GAME, TABLE, POSITION = (0x81330000, 0x81340000, 0x81000000,
                                      0x81200000, 0x81280000)
GLOBAL_BASE = 0x801A0000
REPORT = ROOT / "build/research/player-combat-environment-boxes-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fbits(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]


def fixture(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    count, query_index, old_index, state, point_bits, selected, seed = case
    rng = random.Random(seed)
    cpu.mem_write(SELF, bytes(rng.getrandbits(8) for _ in range(0x400)))
    cpu.mem_write(OWNER, bytes(rng.getrandbits(8) for _ in range(0xB400)))
    cpu.mem_write(SELF + 0x64, struct.pack(">I", OWNER))
    cpu.mem_write(SELF + 0x138, bytes((old_index,)))
    cpu.mem_write(OWNER + 0x8740, bytes((state,)))
    cpu.mem_write(GAME, bytes(0x2E000))
    cpu.mem_write(GLOBAL_BASE + 0x5B44, struct.pack(">I", GAME))
    cpu.mem_write(GAME + 0x4B8, struct.pack(">I", TABLE))
    table_size = 0x800 + max(1, count) * 0x7C
    table = bytearray(rng.getrandbits(8) for _ in range(table_size))
    table[0x7CC] = count
    for index in range(count):
        base = index * 0x7C
        # Default boxes are well away from the query point.
        vals = (100.0 + index, 100.0, 100.0, 101.0 + index, 101.0, 101.0)
        struct.pack_into(">6f", table, base, *vals)
    point = struct.unpack(">3f", struct.pack(">3I", *point_bits))
    if selected is not None and selected < count:
        base = selected * 0x7C
        struct.pack_into(">6f", table, base, -10.0, -10.0, -10.0, 10.0, 10.0, 10.0)
        # Earlier records can also contain the point to establish first-match behavior.
        if selected > 0 and case[6] % 3 == 0:
            struct.pack_into(">6f", table, 0, -20.0, -20.0, -20.0, 20.0, 20.0, 20.0)
    cpu.mem_write(TABLE, bytes(table))
    cpu.mem_write(POSITION, struct.pack(">3I", *point_bits))
    cpu.mem_write(STACK - 0x100, bytes(rng.getrandbits(8) for _ in range(0x200)))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_25, query_index)
    cpu.reg_write(UC_PPC_REG_26, POSITION)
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
    rng = random.Random(0xB320)
    point_edges = [ (fbits(0.0), fbits(0.0), fbits(0.0)),
                    (fbits(-10.0), fbits(0.0), fbits(0.0)),
                    (fbits(10.0), fbits(0.0), fbits(0.0)),
                    (0x7FC00001, fbits(0.0), fbits(0.0)),
                    (fbits(0.0), 0x7FC00001, fbits(0.0)),
                    (fbits(0.0), fbits(0.0), 0x7FC00001),
                    (0x7F800000, 0xFF800000, fbits(1.0)) ]
    counts = (0, 1, 2, 8, 127, 128, 129, 255)
    cases = []
    for index in range(512):
        count = counts[index % len(counts)] if index < 128 else rng.randrange(256)
        query_index = rng.getrandbits(32)
        old_index = rng.randrange(256)
        state = index % 256
        point = point_edges[index % len(point_edges)] if index < len(point_edges) * 8 else tuple(
            rng.getrandbits(32) for _ in range(3))
        selected = None if count == 0 or index % 5 == 0 else rng.randrange(count)
        cases.append((count, query_index, old_index, state, point, selected, 0xB320 + index))

    for index, case in enumerate(cases):
        fixture(original, case)
        fixture(candidate, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=2000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_owner = bytes(original.cpu.mem_read(OWNER, 0xB400))
        expected_table = bytes(original.cpu.mem_read(TABLE, 0x800 + max(1, case[0]) * 0x7C))
        expected_offset = struct.unpack(">I", bytes(original.cpu.mem_read(STACK - 0x100 + 0x8C, 4)))[0]

        actual_offset = candidate.call(NAME, SELF, GLOBAL_BASE, POSITION, case[1])
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_owner = bytes(candidate.cpu.mem_read(OWNER, 0xB400))
        actual_table = bytes(candidate.cpu.mem_read(TABLE, 0x800 + max(1, case[0]) * 0x7C))
        if ((expected_self, expected_owner, expected_table, expected_offset) !=
                (actual_self, actual_owner, actual_table, actual_offset)):
            raise AssertionError({"case": index, "fixture": case[:6],
                                  "selection": (expected_self[0x138], actual_self[0x138]),
                                  "latch": (expected_self[0x134:0x138].hex(), actual_self[0x134:0x138].hex()),
                                  "stack_offset": (expected_offset, actual_offset),
                                  "owner_equal": expected_owner == actual_owner,
                                  "table_equal": expected_table == actual_table})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_environment_boxes.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; compares selected index, latch word, unchanged owner/table state, and the query-index stack temporary. Covers counts through 255, signed-byte index behavior, first-match selection, all owner states, boundary and unordered float inputs, and randomized bit patterns.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
