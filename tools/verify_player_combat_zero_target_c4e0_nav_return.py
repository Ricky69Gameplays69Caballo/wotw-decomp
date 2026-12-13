"""Verify the C4E0 navigation helper and stack-state continuation to C558."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_17,
    UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACC4E0NavReturnPath"
START, ROUTE = 0x8004C4E0, 0x8004C558
SELF, POSITION, INPUT, OUTPUT = 0x81330000, 0x815EA800, 0x81E00000, 0x81D00000
GLOB_BASE, NAV = 0x81380000, 0x815E6000
REPORT = ROOT / "build/research/player-combat-zero-target-c4e0-nav-return-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    flag, stack_value, state, old_result, blocked, position, bounds, r29 = case
    rng = random.Random(0xC4E00000 ^ (flag << 24) ^ (state << 8) ^ old_result)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", instance, 0x9C, state)
    struct.pack_into(">I", instance, 0xA4, old_result)
    struct.pack_into(">I", instance, 0xA8, blocked)
    cpu.mem_write(SELF, bytes(instance))

    cpu.mem_write(0x801A5B44, struct.pack(">I", GLOB_BASE))
    cpu.mem_write(GLOB_BASE + 0x4B8, struct.pack(">I", NAV))
    nav = bytearray(0x800)
    struct.pack_into(">I", nav, 0x7CC, 0)
    nav[0x7CC] = 1
    nav[0x79] = 4 if flag else 0
    min_x, max_x, min_y, max_y, min_z, max_z = bounds
    for offset, value in zip((0, 0xC, 4, 0x10, 8, 0x14),
                             (min_x, max_x, min_y, max_y, min_z, max_z)):
        struct.pack_into(">f", nav, offset, value)
    cpu.mem_write(NAV, bytes(nav))
    cpu.mem_write(POSITION, struct.pack(">3f", *position))

    frame = bytearray(0x120)
    struct.pack_into(">I", frame, 0x80, stack_value)
    cpu.mem_write(STACK - 0x100, bytes(frame))
    cpu.mem_write(INPUT, struct.pack(">IIII", SELF, POSITION, stack_value, r29))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_17, POSITION)
    cpu.reg_write(UC_PPC_REG_28, 0xCAFE1234)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_c4e0_nav_return_path")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    reached = {"route": False}

    def stop_at_join(cpu, address, size, data):
        if address == ROUTE:
            reached["route"] = True
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)
    rng = random.Random(0xC4E0)
    cases = []
    bounds = (-5.0, 5.0, -5.0, 5.0, -5.0, 5.0)
    for nav_flag in (0, 1):
        for inside in (0, 1):
            position = (0.0, 0.0, 0.0) if inside else (6.0, 0.0, 0.0)
            for stack_value in (0, 1, 0xFFFFFFFF):
                for state in (0, 1, 2):
                    for old_result in (0, 1):
                        for blocked in (0, 1):
                            cases.append((nav_flag, stack_value, state, old_result, blocked,
                                          position, bounds, rng.getrandbits(32)))
    for _ in range(768):
        nav_flag = rng.randrange(2)
        bounds = (-10.0, 10.0, -10.0, 10.0, -10.0, 10.0)
        position = tuple(rng.uniform(-12, 12) for _ in range(3))
        cases.append((nav_flag, rng.getrandbits(32), rng.getrandbits(32),
                      rng.getrandbits(1), rng.getrandbits(1), position, bounds,
                      rng.getrandbits(32)))

    for index, case in enumerate(cases):
        setup(original, case)
        reached["route"] = False
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=4000)
        if not reached["route"]:
            raise AssertionError({"case": index, "input": case, "pc":
                hex(original.cpu.reg_read(UC_PPC_REG_PC)), "reason": "DOL missed C558"})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        expected_nav = bytes(original.cpu.mem_read(NAV, 0x800))

        setup(candidate, case)
        candidate.cpu.mem_write(OUTPUT, bytes(8))
        candidate.call(NAME, INPUT, OUTPUT, instruction_budget=4000)
        route, actual_r29 = struct.unpack(">II", candidate.cpu.mem_read(OUTPUT, 8))
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_nav = bytes(candidate.cpu.mem_read(NAV, 0x800))
        if route != ROUTE or actual_r29 != expected_r29 or actual_self != expected_self or actual_nav != expected_nav:
            raise AssertionError({"case": index, "input": case, "route": hex(route),
                "expected_r29": hex(expected_r29), "actual_r29": hex(actual_r29),
                "self_diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:12],
                "nav_diffs": [i for i, (a, b) in enumerate(zip(expected_nav, actual_nav)) if a != b][:12]})

    source = ROOT / "research/player_combat_zero_target_c4e0_nav_return_path.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_c4e0_nav_return_path.ld"
    report = {"status": "passed", "name": NAME, "address": START, "cases": len(cases),
        "dol_sha1": dol.sha1, "routes": [hex(ROUTE)],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [{"name": "func_8004A524", "address": "0x8004A524",
            "treatment": "pristine-DOL dependency; navigation records and returned instance state compared"}],
        "scope": "Covers nav-gate invocation, cached result/latch behavior, stack-dependent state and r29 flags from C4E0 through C558. Compares full instance and navigation record; helper executes from pristine DOL.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_c4e0_nav_return_path.cpp": sha(source),
            "research/player_combat_zero_target_c4e0_nav_return_path.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_c4e0_nav_return.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_c4e0_nav_return_path.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL C4E0 navigation-return comparisons")


if __name__ == "__main__":
    main()
