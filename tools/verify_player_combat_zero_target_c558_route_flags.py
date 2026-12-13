"""Verify the C558 stack/player-type route flags through C5E0."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_22,
    UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_CR, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACC558RouteFlagsPath"
START, ROUTE = 0x8004C558, 0x8004C5E0
SELF, PLAYER, INPUT, OUTPUT = 0x81330000, 0x81430000, 0x81E00000, 0x81D00000
CR3_MASK = 0x000F0000
REPORT = ROOT / "build/research/player-combat-zero-target-c558-route-flags-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    r22, r29, stack70, stack74, stack80, player_type, cr3 = case
    rng = random.Random(0xC558 ^ r22 ^ r29)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", instance, 0x64, PLAYER)
    cpu.mem_write(SELF, bytes(instance))
    player = bytearray(rng.getrandbits(8) for _ in range(0x8800))
    player[0x87AE] = player_type & 0xFF
    cpu.mem_write(PLAYER, bytes(player))
    frame = bytearray(0x120)
    for offset, value in ((0x70, stack70), (0x74, stack74), (0x80, stack80)):
        struct.pack_into(">I", frame, offset, value)
    cpu.mem_write(STACK - 0x100, bytes(frame))
    cpu.mem_write(INPUT, struct.pack(">IIIIIII", SELF, PLAYER, r22, r29,
        stack70, stack74, stack80))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_22, r22)
    cpu.reg_write(UC_PPC_REG_28, 0xCAFE1234)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_CR, (cr3 & 0xF) << 16)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_c558_route_flags")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    reached = {"route": False}

    def stop_at_join(cpu, address, size, data):
        if address == ROUTE:
            reached["route"] = True
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)
    rng = random.Random(0xC558)
    cases = []
    for r22 in range(128):
        for stack70, stack74, stack80 in ((0, 0, 0), (0, 1, 0), (0, 1, 1),
                                          (1, 0, 0), (0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF)):
            for player_type in (0, 0x62, 0x63, 0x64):
                cases.append((r22, rng.getrandbits(32), stack70, stack74, stack80,
                              player_type, rng.randrange(16)))
    for _ in range(1024):
        cases.append((rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32),
            rng.getrandbits(32), rng.getrandbits(32), rng.randrange(256), rng.randrange(16)))

    for index, case in enumerate(cases):
        setup(original, case)
        reached["route"] = False
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=128)
        if not reached["route"]:
            raise AssertionError({"case": index, "input": case, "pc":
                hex(original.cpu.reg_read(UC_PPC_REG_PC)), "reason": "DOL missed C5E0"})
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        expected_cr3 = original.cpu.reg_read(UC_PPC_REG_CR) & CR3_MASK

        setup(candidate, case)
        candidate.cpu.mem_write(OUTPUT, bytes(8))
        for register in range(32):
            candidate.cpu.reg_write(UC_PPC_REG_0 + register, 0)
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_CR, (case[6] & 0xF) << 16)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 4, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=128)
        route, actual_r29 = struct.unpack(">II", candidate.cpu.mem_read(OUTPUT, 8))
        actual_cr3 = candidate.cpu.reg_read(UC_PPC_REG_CR) & CR3_MASK
        if route != ROUTE or actual_r29 != expected_r29 or actual_cr3 != expected_cr3:
            raise AssertionError({"case": index, "input": case, "route": hex(route),
                "expected_r29": hex(expected_r29), "actual_r29": hex(actual_r29),
                "expected_cr3": hex(expected_cr3), "actual_cr3": hex(actual_cr3)})

    source = ROOT / "research/player_combat_zero_target_c558_route_flags.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_c558_route_flags.ld"
    report = {"status": "passed", "name": NAME, "address": START, "cases": len(cases),
        "dol_sha1": dol.sha1, "routes": [hex(ROUTE)],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [],
        "scope": "Covers C558 r22 bit 0x40, SP+0x70/0x74/0x80, player type 0x63, r29 flag updates and unconditional r22 bit 0x20 flag, through C5E0; preserves CR3.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_c558_route_flags.cpp": sha(source),
            "research/player_combat_zero_target_c558_route_flags.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_c558_route_flags.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_c558_route_flags.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL C558 route-flag comparisons")


if __name__ == "__main__":
    main()
