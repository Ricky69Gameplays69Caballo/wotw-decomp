"""Verify the C720 nearest-object call and sentinel/state route decisions."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_28,
    UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACC720NearestObjectGatePath"
START = 0x8004C720
ROUTES = (0x8004C850, 0x8004C858, 0x8004C75C)
SELF, PLAYER, ENV = 0x81330000, 0x81430000, 0x81600000
GLOB_BASE, PROP = 0x81380000, 0x81B00000
INPUT, OUTPUT, OUT_DISTANCE = 0x81E00000, 0x81D00000, 0x81D10000
ENV_SIZE = 0x22AC + 50 * 0x1BB0
REPORT = ROOT / "build/research/player-combat-zero-target-c720-nearest-object-gate-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    target_mode, state_flag, object_index, r29, seed = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    struct.pack_into(">I", self_data, 0x40, state_flag)
    cpu.mem_write(SELF, bytes(self_data))

    player = bytearray(rng.getrandbits(8) for _ in range(0xB400))
    struct.pack_into(">f", player, 0xAFD0, 2.0)
    struct.pack_into(">3f", player, 0xB300, 0.0, 0.0, 0.0)
    struct.pack_into(">f", player, 0x87A4, 1.0)
    player[0x87B0] = 0xFF
    cpu.mem_write(PLAYER, bytes(player))

    env = bytearray(ENV_SIZE)
    if target_mode:
        obj = 0x22AC + object_index * 0x1BB0
        env[obj + 0x1BA4] = 6
        struct.pack_into(">I", env, obj + 0x1B94, PROP)
        struct.pack_into(">3f", env, obj + 0x1B6C, 2.0, 0.0, 0.0)
        struct.pack_into(">3f", env, obj + 0x1B84, 100.0, 0.0, 0.0)
        prop_info = bytearray(0x80)
        prop_info[0x7C] = 20
        cpu.mem_write(PROP, bytes(prop_info))
    cpu.mem_write(ENV, bytes(env))
    cpu.mem_write(0x801A5B44, struct.pack(">I", GLOB_BASE))
    cpu.mem_write(GLOB_BASE + 0x2D87C, struct.pack(">I", ENV))

    sentinel = rng.getrandbits(32)
    cpu.mem_write(OUT_DISTANCE, struct.pack(">I", sentinel))
    cpu.mem_write(STACK + 0x88, struct.pack(">I", OUT_DISTANCE))
    cpu.mem_write(INPUT, struct.pack(">IIII", SELF, PLAYER, OUT_DISTANCE, r29))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_28, 0xCAFEBABE)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_c720_nearest_object_gate")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    reached = {"route": None}

    def stop_at_route(cpu, address, size, data):
        if address in ROUTES:
            reached["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_route)
    cases = []
    rng = random.Random(0xC720)
    for target_mode in (0, 1):
        for state_flag in (0, 1, 0xFFFFFFFF):
            for object_index in (0, 1, 7, 31, 49):
                for bit0 in (0, 1):
                    for _ in range(16):
                        cases.append((target_mode, state_flag, object_index,
                                      (rng.getrandbits(31) << 1) | bit0, rng.getrandbits(32)))
    for _ in range(512):
        cases.append((rng.randrange(2), rng.getrandbits(32), rng.randrange(50),
                      rng.getrandbits(32), rng.getrandbits(32)))

    for index, case in enumerate(cases):
        setup(original, case)
        reached["route"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=50000)
        if reached["route"] is None:
            raise AssertionError({"case": index, "input": case, "pc":
                hex(original.cpu.reg_read(UC_PPC_REG_PC)), "reason": "DOL missed an expected route"})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_distance = bytes(original.cpu.mem_read(OUT_DISTANCE, 4))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        expected_result = original.cpu.reg_read(UC_PPC_REG_0 + 3)

        setup(candidate, case)
        candidate.cpu.mem_write(OUTPUT, bytes(12))
        for register in range(32):
            candidate.cpu.reg_write(UC_PPC_REG_0 + register, 0)
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_28, 0xCAFEBABE)
        candidate.cpu.reg_write(UC_PPC_REG_29, case[3])
        candidate.cpu.reg_write(UC_PPC_REG_31, SELF)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 4, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=50000)
        route, result, actual_r29 = struct.unpack(">III", candidate.cpu.mem_read(OUTPUT, 12))
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_distance = bytes(candidate.cpu.mem_read(OUT_DISTANCE, 4))
        actual_r28 = candidate.cpu.reg_read(UC_PPC_REG_28)
        if (route != reached["route"] or result != expected_result or
                actual_r29 != expected_r29 or actual_r28 != expected_r28 or
                actual_self != expected_self or actual_distance != expected_distance):
            raise AssertionError({"case": index, "input": case,
                "expected_route": hex(reached["route"]), "actual_route": hex(route),
                "expected_result": hex(expected_result), "actual_result": hex(result),
                "expected_r29": hex(expected_r29), "actual_r29": hex(actual_r29),
                "self_diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:12],
                "distance_expected": expected_distance.hex(), "distance_actual": actual_distance.hex()})

    source = ROOT / "research/player_combat_zero_target_c720_nearest_object_gate.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_c720_nearest_object_gate.ld"
    report = {"status": "passed", "name": NAME, "address": START, "cases": len(cases),
        "dol_sha1": dol.sha1, "routes": [hex(route) for route in ROUTES],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [{"name": "func_8004A7C0", "address": "0x8004A7C0",
            "treatment": "pristine-DOL dependency; environment objects, result, distance and caller effects compared"}],
        "scope": "Covers C720 nearest-object call, 0x63 sentinel branch to C850, non-sentinel r29 bit-0 clear, and self+0x40 selection of C858/C75C. Compares full instance and output distance.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_c720_nearest_object_gate.cpp": sha(source),
            "research/player_combat_zero_target_c720_nearest_object_gate.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_c720_nearest_object_gate.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_c720_nearest_object_gate.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL C720 nearest-object-gate comparisons")


if __name__ == "__main__":
    main()
