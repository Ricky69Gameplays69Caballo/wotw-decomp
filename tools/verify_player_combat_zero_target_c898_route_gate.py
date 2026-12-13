"""Verify the initial C898 route gate through CA24 or C8B4."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_22,
    UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACC898RouteGate"
START, ROUTES = 0x8004C898, (0x8004CA24, 0x8004C8B4)
SELF, PLAYER, INPUT, OUTPUT = 0x81330000, 0x81430000, 0x81E00000, 0x81D00000
REPORT = ROOT / "build/research/player-combat-zero-target-c898-route-gate-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    flags, player_state, seed = case
    rng = random.Random(seed)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", instance, 0x64, PLAYER)
    cpu.mem_write(SELF, bytes(instance))
    player = bytearray(rng.getrandbits(8) for _ in range(0x8800))
    player[0x87AE] = player_state
    cpu.mem_write(PLAYER, bytes(player))
    cpu.mem_write(INPUT, struct.pack(">II", SELF, flags))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_22, flags)
    cpu.reg_write(UC_PPC_REG_28, 0xCAFEBABE)
    cpu.reg_write(UC_PPC_REG_29, 0x89ABCDEF)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_c898_route_gate")
    original = PowerPCMachine(dol, {"original": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    reached = {"route": None}

    def stop(cpu, address, size, data):
        if address in ROUTES:
            reached["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop)
    cases = []
    rng = random.Random(0xC898)
    for bit in (0, 0x80, 0x180, 0xFFFFFFFF):
        for state in (0, 0x62, 0x63, 0x64, 0xFF):
            for _ in range(40):
                cases.append((bit if rng.randrange(2) else bit & ~0x80,
                              state, rng.getrandbits(32)))
    for _ in range(800):
        cases.append((rng.getrandbits(32), rng.randrange(256), rng.getrandbits(32)))

    for index, case in enumerate(cases):
        setup(original, case)
        reached["route"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=10000)
        if reached["route"] is None:
            raise AssertionError({"case": index, "input": case, "reason": "DOL missed route"})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)

        setup(candidate, case)
        candidate.cpu.mem_write(OUTPUT, bytes(4))
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_4, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=10000)
        route = struct.unpack(">I", candidate.cpu.mem_read(OUTPUT, 4))[0]
        if (route != reached["route"] or bytes(candidate.cpu.mem_read(SELF, 0x400)) != expected_self or
                candidate.cpu.reg_read(UC_PPC_REG_28) != expected_r28 or
                candidate.cpu.reg_read(UC_PPC_REG_29) != expected_r29):
            raise AssertionError({"case": index, "input": case,
                "route_expected": hex(reached["route"]), "route_actual": hex(route)})

    source = ROOT / "research/player_combat_zero_target_c898_route_gate.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_c898_route_gate.ld"
    report = {"status": "passed", "name": NAME, "address": START, "cases": len(cases),
        "dol_sha1": dol.sha1, "routes": [hex(route) for route in ROUTES],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "scope": "C898 route gate: r22 bit 0x80 and player+0x87AE sentinel comparison. Compares route, full self instance and preserved r28/r29.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_c898_route_gate.cpp": sha(source),
            "research/player_combat_zero_target_c898_route_gate.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_c898_route_gate.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_c898_route_gate.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL C898 route-gate comparisons")


if __name__ == "__main__":
    main()
