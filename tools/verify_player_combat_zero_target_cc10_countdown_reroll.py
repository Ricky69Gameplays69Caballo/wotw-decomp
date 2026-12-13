"""Differentially verify the func_8004AFAC CC10 player-7 countdown and reroll through the CCC8 join."""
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

NAME = "Func8004AFACCC10CountdownReroll"
START, JOIN, RANDOM_NUMBER = 0x8004CC10, 0x8004CCC8, 0x80004C18
SELF, PLAYER = 0x81330000, 0x81430000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
FPS = 0x800FC960
REPORT = ROOT / "build/research/player-combat-zero-target-cc10-countdown-reroll-verification.json"
CONSTANT_ADDRESSES = (0x800F4AD0, 0x800F4AE0, 0x800F4AF8)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    countdown_bits, player_byte, fps, r28, r29, seed = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    struct.pack_into(">I", self_data, 0x2C4, countdown_bits)
    cpu.mem_write(SELF, bytes(self_data))
    player = bytearray(rng.getrandbits(8) for _ in range(0x87B0))
    player[0x87AF] = player_byte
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
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_cc10_countdown_reroll")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    draws = {"values": [], "index": 0, "args": []}

    def hook_random(cpu, address, size, data):
        if address == RANDOM_NUMBER:
            i = draws["index"]
            if i >= len(draws["values"]):
                raise AssertionError("unexpected DUN_RandomNumber call")
            args = (cpu.reg_read(UC_PPC_REG_0 + 3), cpu.reg_read(UC_PPC_REG_0 + 4))
            if args != (0, 100):
                raise AssertionError({"unexpected DUN_RandomNumber arguments": args})
            cpu.reg_write(UC_PPC_REG_0 + 3, draws["values"][i])
            draws["index"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_random)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    rng = random.Random(0xCC10)
    countdowns = [0x00000000, 0x80000000, 0x3F800000, 0xBF800000, 0x3F000000, 0x3F7FFFFF,
                  0x3F800001, 0x40000000, 0x7FC00000, 0x7F800000, 0xFF800000, 0x00000001,
                  0xC0A00000, 0x42C80000]
    player_bytes = [7, 6, 8, 0, 0xFF, 7, 1]
    fps_values = [0, 1, 30, 60, 255, 0xFFFFFFFF]
    cases = []
    for countdown in countdowns:
        for player_byte in player_bytes:
            for fps in fps_values:
                cases.append((countdown, player_byte, fps,
                              rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))
    for _ in range(4000):
        cases.append((rng.choice(countdowns + [rng.getrandbits(32)]),
                      rng.choice(player_bytes + [rng.randrange(256)]),
                      rng.choice(fps_values + [rng.getrandbits(32)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))
    rolls = [0, 1, 50, 99, 100, 123]

    histogram = {0: 0, 1: 0}
    for index, case in enumerate(cases):
        draws["values"] = [rolls[index % len(rolls)]]
        draws["index"] = 0
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach CCC8 join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        used_draws = draws["index"]
        draws["index"] = 0
        histogram[used_draws] += 1

        setup(candidate, case)
        candidate.cpu.mem_write(INPUT, struct.pack(">III", SELF, case[3], case[4]))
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
                or draws["index"] != used_draws):
            raise AssertionError({"case": index, "input": case,
                "diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:12],
                "r28": [hex(expected_r28), hex(out_r28)], "r29": [hex(expected_r29), hex(out_r29)],
                "rng_draws": [used_draws, draws["index"]]})

    source = ROOT / "research/player_combat_zero_target_cc10_countdown_reroll.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_cc10_countdown_reroll.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "rng_draw_histogram": {str(k): v for k, v in histogram.items()},
        "routes": ["0x8004ccc8"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance and returned r28/r29 across the player-byte 0x87AF == 7 test, the FPS-scaled countdown at self+0x2C4, the nonpositive-countdown DUN_RandomNumber(0,100) reroll and r29 bit 0x10, through the CCC8 join. DUN_RandomNumber is intercepted at its call boundary with arguments (0,100) asserted in both executions.",
        "dependencies": [{"name": "DUN_RandomNumber__Fii", "address": "0x80004C18", "treatment": "deterministic values intercepted identically at the call boundary; arguments 0 and 100 asserted"},
            {"name": "u8FramesPerSecond", "address": "0x800FC960", "treatment": "read from the verifier-written fixture in both executions"}],
        "constants_from_dol": {hex(a): dol.read(a, 4).hex() for a in CONSTANT_ADDRESSES},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_cc10_countdown_reroll.cpp": sha(source),
            "research/player_combat_zero_target_cc10_countdown_reroll.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_cc10_countdown_reroll.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_cc10_countdown_reroll.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL CC10 countdown-reroll comparisons")


if __name__ == "__main__":
    main()
