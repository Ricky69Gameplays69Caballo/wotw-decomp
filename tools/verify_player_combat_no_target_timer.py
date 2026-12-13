"""Differentially verify the no-target timer continuation in func_8004AFAC."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_16,
    UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACNoTargetTimerPath"
START = 0x8004BDBC
ROUTES = (0x8004BE30, 0x8004C418)
SELF, INPUT, OUTPUT = 0x81330000, 0x81E00000, 0x81D00000
FRAME = STACK - 0x90
FPS_GLOBAL = 0x800FC960
REPORT = ROOT / "build/research/player-combat-no-target-timer-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case, seed, candidate=False):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    instance = bytearray(random.Random(seed).getrandbits(8) for _ in range(0x400))
    _, fps, timer, step, expiry, r16, r28, r29, actor_state = case
    struct.pack_into(">f", instance, 0x2D4, timer)
    cpu.mem_write(SELF, bytes(instance))
    cpu.mem_write(FPS_GLOBAL, struct.pack(">I", fps & 0xFFFFFFFF))
    cpu.mem_write(0x800F4AE0, struct.pack(">f", step))
    cpu.mem_write(0x800F4B10, struct.pack(">f", expiry))
    packed = struct.pack(">IIII", SELF, r16, r28, r29)
    cpu.mem_write(INPUT, packed)
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_16, r16)
    cpu.reg_write(UC_PPC_REG_28, r28)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    # Actor-state byte is included in the fixture and retained for the join path.
    cpu.mem_write(SELF + 0x87AE, bytes([actor_state]))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_no_target_timer_path")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    captured = {"route": None}

    def stop_at_route(cpu, address, size, data):
        if address in ROUTES:
            captured["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_route)
    rng = random.Random(0xBDBC)
    cases = []
    # Explicit pass-through cases cover the existing r16=1 branch.
    for value in range(256):
        cases.append((0, 60, -1.0, 1.0, 0.0, 1, value, value ^ 0x55, value))
    for fps in (1, 2, 29, 30, 60, 255, 0xFFFFFFFF):
        for expiry in (-2.0, -1.0, 0.0, 0.5, 1.0, 10.0):
            for timer in (expiry - 1.0, expiry, expiry + 1.0):
                cases.append((0, fps, timer, 0.5, expiry, 0, 0x12345678,
                              0x87654321, rng.randrange(256)))
    for _ in range(2048):
        fps = rng.choice((1, 2, 30, 60, 255, 0xFFFFFFFF, rng.getrandbits(32)))
        cases.append((0, fps, rng.uniform(-100, 100), rng.uniform(-50, 50),
                      rng.uniform(-100, 100), 0, rng.getrandbits(32),
                      rng.getrandbits(32), rng.randrange(256)))

    for index, case in enumerate(cases):
        setup(original, case, 0xBDBC0000 + index)
        captured["route"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=128)
        expected_route = captured["route"]
        if expected_route is None:
            raise AssertionError({"case": index, "reason": "DOL reached no expected join/exit",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_timer = bytes(original.cpu.mem_read(SELF + 0x2D4, 4))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)

        setup(candidate, case, 0xBDBC0000 + index, candidate=True)
        output = struct.pack(">III", 0, 0, 0)
        candidate.cpu.mem_write(OUTPUT, output)
        candidate.call(NAME, INPUT, OUTPUT, instruction_budget=256)
        actual_route, actual_r28, actual_r29 = struct.unpack(">III", candidate.cpu.mem_read(OUTPUT, 12))
        actual_timer = bytes(candidate.cpu.mem_read(SELF + 0x2D4, 4))
        if (actual_route, actual_timer, actual_r28, actual_r29) != (
                expected_route, expected_timer, expected_r28, expected_r29):
            raise AssertionError({"case": index, "input": case,
                "expected_route": hex(expected_route), "actual_route": hex(actual_route),
                "expected_timer": expected_timer.hex(), "actual_timer": actual_timer.hex(),
                "expected_r28": hex(expected_r28), "actual_r28": hex(actual_r28),
                "expected_r29": hex(expected_r29), "actual_r29": hex(actual_r29)})

    source = ROOT / "research/player_combat_no_target_timer_path.cpp"
    linker_script = ROOT / "research/player_combat_no_target_timer_path.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1, "routes": [hex(x) for x in ROUTES],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [],
        "scope": "Covers the func_8004AFAC no-target timer continuation at 0x8004BDBC. Compares timer memory, r28/r29 state, and exact terminal route for the pass-through branch and FPS-scaled timer update/expiry behavior. The common join at 0x8004BE30 represents both actor-state branches; stack conversion temporaries are excluded.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_no_target_timer_path.cpp": sha(source),
            "research/player_combat_no_target_timer_path.ld": sha(linker_script),
            "tools/verify_player_combat_no_target_timer.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_no_target_timer_path.elf", "elf_sha256": sha(elf),
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL no-target timer comparisons")


if __name__ == "__main__":
    main()
