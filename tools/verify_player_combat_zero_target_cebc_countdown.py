"""Differentially verify the func_8004AFAC CEBC player-0x2F countdown through the CF60 / D000 joins."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACCEBCPlayerCountdown"
START, JOINS = 0x8004CEBC, (0x8004CF60, 0x8004D000)
RANDOM_NUMBER = 0x80004C18
SELF, PLAYER = 0x81330000, 0x81430000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
FPS = 0x800FC960
REPORT = ROOT / "build/research/player-combat-zero-target-cebc-countdown-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    player_byte, countdown, toggle, fps, r28, r29, seed = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    struct.pack_into(">H", self_data, 0x58, countdown & 0xFFFF)
    self_data[0x5A] = toggle & 0xFF
    cpu.mem_write(SELF, bytes(self_data))
    player = bytearray(rng.getrandbits(8) for _ in range(0x8800))
    player[0x8740] = player_byte
    cpu.mem_write(PLAYER, bytes(player))
    cpu.mem_write(FPS, struct.pack(">I", fps))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_28, r28)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_cebc_countdown")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    draws = {"values": [], "index": 0}

    def hook_random(cpu, address, size, data):
        if address == RANDOM_NUMBER:
            args = (cpu.reg_read(UC_PPC_REG_0 + 3), cpu.reg_read(UC_PPC_REG_0 + 4))
            if args != (50, 100):
                raise AssertionError({"unexpected DUN_RandomNumber arguments": args})
            if draws["index"] >= len(draws["values"]):
                raise AssertionError("unexpected DUN_RandomNumber call")
            cpu.reg_write(UC_PPC_REG_0 + 3, draws["values"][draws["index"]] & 0xFFFFFFFF)
            draws["index"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def stop_at_join(cpu, address, size, data):
        if address in JOINS:
            draws["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_random)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    rng = random.Random(0xCEBC)
    player_bytes = [0x2F, 0x2F, 0x2E, 0x30, 0x00, 0xFF]
    countdowns = [0x0000, 0x0001, 0xFFFF, 0x7FFF, 0x8000, 0xFFFE, 0x0002]
    toggles = [0, 1, 2, 0xFF]
    fps_values = [0, 1, 30, 60, 255, 0x01000000, 0xFFFFFFFF]
    rolls = [0, 50, 75, 99, 100, 123, 0xFFFFFFFF]
    cases = []
    for pb in player_bytes:
        for countdown in countdowns:
            for toggle in toggles:
                for fps in fps_values:
                    cases.append((pb, countdown, toggle, fps, rng.getrandbits(32),
                                  rng.getrandbits(32), rng.getrandbits(32)))
    for _ in range(5000):
        cases.append((rng.choice(player_bytes + [rng.getrandbits(8)]),
                      rng.choice(countdowns + [rng.getrandbits(16)]),
                      rng.choice(toggles + [rng.getrandbits(8)]),
                      rng.choice(fps_values + [rng.getrandbits(32)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    histogram = {0: 0, 1: 0}
    routes_seen = {}
    for index, case in enumerate(cases):
        draws["values"] = [rolls[index % len(rolls)]]
        draws["index"] = 0
        draws["route"] = None
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if draws.get("route") not in JOINS:
            raise AssertionError({"case": index, "reason": "DOL did not reach a join",
                                  "route": draws.get("route")})
        routes_seen[draws["route"]] = routes_seen.get(draws["route"], 0) + 1
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        used = draws["index"]
        histogram[used] += 1

        draws["index"] = 0
        setup(candidate, case)
        candidate.cpu.mem_write(INPUT, struct.pack(">III", SELF, case[4], case[5]))
        candidate.cpu.mem_write(OUTPUT, bytes(8))
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_4, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        out_r28, out_r29 = struct.unpack(">II", bytes(candidate.cpu.mem_read(OUTPUT, 8)))
        if (actual_self != expected_self or out_r28 != expected_r28 or out_r29 != expected_r29
                or draws["index"] != used):
            raise AssertionError({"case": index, "input": case,
                "diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:12],
                "r28": [hex(expected_r28), hex(out_r28)], "r29": [hex(expected_r29), hex(out_r29)],
                "calls": [used, draws["index"]]})

    source = ROOT / "research/player_combat_zero_target_cebc_countdown.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_cebc_countdown.ld"
    report = {"status": "passed", "name": NAME, "address": START, "joins": [hex(j) for j in JOINS],
        "cases": len(cases), "dol_sha1": dol.sha1,
        "rng_draw_histogram": {str(k): v for k, v in histogram.items()},
        "join_histogram": {hex(k): v for k, v in routes_seen.items()},
        "routes": ["0x8004cf60", "0x8004d000"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance and returned r28/r29 across the player byte 0x8740 == 0x2F gate, the signed self+0x58 countdown test, the toggle at self+0x5A, the DUN_RandomNumber(50,100) reroll scaled by u8FramesPerSecond/100 and truncated to the halfword, and the unconditional halfword decrement, through joins 0x8004CF60 and 0x8004D000.",
        "dependencies": [{"name": "DUN_RandomNumber__Fii", "address": "0x80004C18",
            "treatment": "intercepted at the call boundary; arguments (50,100) asserted; deterministic return values"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_cebc_countdown.cpp": sha(source),
            "research/player_combat_zero_target_cebc_countdown.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_cebc_countdown.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_cebc_countdown.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL CEBC countdown comparisons")


if __name__ == "__main__":
    main()
