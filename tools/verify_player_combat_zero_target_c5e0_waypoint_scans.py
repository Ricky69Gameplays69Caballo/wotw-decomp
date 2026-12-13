"""Verify both waypoint scan counters through the C720 continuation."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_26,
    UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACC5E0WaypointScansPath"
START, ROUTE = 0x8004C5E0, 0x8004C720
SELF, PLAYER, INPUT, OUTPUT = 0x81330000, 0x81430000, 0x81E00000, 0x81D00000
GLOB_BASE, MATCH = 0x81380000, 0x815E4000
TABLES = ((0x801825BC, 0x8018261C),)
REPORT = ROOT / "build/research/player-combat-zero-target-c5e0-waypoint-scans-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    gates, arena, player_state, idx0, idx1, point_mode, offset = case
    rng = random.Random(0xC5E0 + idx0 * 17 + idx1)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", instance, 0x300, 1 if gates & 1 else 0)
    struct.pack_into(">I", instance, 0x64, PLAYER)
    instance[0x130], instance[0x131] = idx0 & 0xFF, idx1 & 0xFF
    cpu.mem_write(SELF, bytes(instance))
    player = bytearray(rng.getrandbits(8) for _ in range(0xB400))
    struct.pack_into(">I", player, 0x87D8, 1 if gates & 2 else 0)
    player[0x8740] = player_state & 0xFF

    dol = setup.dol
    pos_x = pos_z = 0.0
    if point_mode in (0, 1):
        table_address, counter_index = ((0x801825BC, idx0) if point_mode == 0
                                        else (0x8018261C, idx1))
        waypoint = struct.unpack(">3f", dol.read(table_address + (counter_index & 0xFF) * 12, 12))
        pos_x, pos_z = waypoint[0] + offset, waypoint[2] + offset
    elif point_mode == 2:
        pos_x, pos_z = 10000.0 + offset, -10000.0 - offset
    struct.pack_into(">3f", player, 0xB300, pos_x, 0.0, pos_z)
    cpu.mem_write(PLAYER, bytes(player))

    cpu.mem_write(0x801A5B44, struct.pack(">I", GLOB_BASE))
    cpu.mem_write(GLOB_BASE + 0x518, struct.pack(">I", MATCH))
    cpu.mem_write(MATCH + 0x5BD, bytes([arena & 0xFF]))
    cpu.mem_write(INPUT, struct.pack(">II", SELF, PLAYER))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_26, PLAYER + 0xB300)
    cpu.reg_write(UC_PPC_REG_28, 0xCAFEBABE)
    cpu.reg_write(UC_PPC_REG_29, 0x12345678)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    setup.dol = dol
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_c5e0_waypoint_scans")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    reached = {"route": False}

    def stop_at_join(cpu, address, size, data):
        if address == ROUTE:
            reached["route"] = True
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)
    rng = random.Random(0x5E0)
    cases = []
    for gates in range(4):
        for arena in (0, 6):
            for player_state in (0, 55, 56, 57, 58, 255):
                for idx0 in (0, 1, 6, 7, 8, 255):
                    for idx1 in (0, 1, 6, 7, 8, 255):
                        for point_mode in (0, 1, 2):
                            cases.append((gates, arena, player_state, idx0, idx1,
                                          point_mode, 0.0))
    for _ in range(512):
        cases.append((rng.randrange(4), rng.choice((0, 1, 5, 6, 7, 255)),
            rng.randrange(256), rng.choice((0, 1, 7, 8, 127, 255)),
            rng.choice((0, 1, 7, 8, 127, 255)), rng.randrange(3), rng.uniform(-0.5, 0.5)))

    for index, case in enumerate(cases):
        setup(original, case)
        reached["route"] = False
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=3000)
        if not reached["route"]:
            raise AssertionError({"case": index, "input": case, "pc":
                hex(original.cpu.reg_read(UC_PPC_REG_PC)), "reason": "DOL missed C720"})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)

        setup(candidate, case)
        candidate.cpu.mem_write(OUTPUT, bytes(4))
        for register in range(32):
            candidate.cpu.reg_write(UC_PPC_REG_0 + register, 0)
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 4, OUTPUT)
        candidate.cpu.reg_write(UC_PPC_REG_26, PLAYER + 0xB300)
        candidate.cpu.reg_write(UC_PPC_REG_28, 0xCAFEBABE)
        candidate.cpu.reg_write(UC_PPC_REG_29, 0x12345678)
        candidate.cpu.reg_write(UC_PPC_REG_31, SELF)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=3000)
        route = struct.unpack(">I", candidate.cpu.mem_read(OUTPUT, 4))[0]
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_r28 = candidate.cpu.reg_read(UC_PPC_REG_28)
        actual_r29 = candidate.cpu.reg_read(UC_PPC_REG_29)
        if route != ROUTE or actual_self != expected_self or actual_r28 != expected_r28 or actual_r29 != expected_r29:
            raise AssertionError({"case": index, "input": case, "route": hex(route),
                "self_diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:12],
                "expected_r28": hex(expected_r28), "actual_r28": hex(actual_r28),
                "expected_r29": hex(expected_r29), "actual_r29": hex(actual_r29)})

    source = ROOT / "research/player_combat_zero_target_c5e0_waypoint_scans.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_c5e0_waypoint_scans.ld"
    report = {"status": "passed", "name": NAME, "address": START, "cases": len(cases),
        "dol_sha1": dol.sha1, "routes": [hex(ROUTE)],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [{"name": "MATHS_VectorMagnitude__FP5Vec3F", "address": "0x800037C0",
            "treatment": "pristine-DOL dependency; output is compared through the full AI instance"}],
        "scope": "Covers player activity gates, both arena waypoint arrays, vector-distance threshold, two byte scan indices with wrap-at-eight behavior, arena-6 player-state gate, and C720 continuation. Compares full AI instance and preserved r28/r29.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_c5e0_waypoint_scans.cpp": sha(source),
            "research/player_combat_zero_target_c5e0_waypoint_scans.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_c5e0_waypoint_scans.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_c5e0_waypoint_scans.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL C5E0 waypoint-scan comparisons")


if __name__ == "__main__":
    main()
