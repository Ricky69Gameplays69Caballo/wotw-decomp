"""Differentially verify the func_8004AFAC D1D8 countdown and r29 bit-test block through the D258 join."""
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

NAME = "Func8004AFACD1D8CountdownBits"
START, JOIN = 0x8004D1D8, 0x8004D258
SELF = 0x81330000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
REPORT = ROOT / "build/research/player-combat-zero-target-d1d8-countdown-bits-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    countdown, r28, r29, seed = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">h", self_data, 0x13A, countdown)
    cpu.mem_write(SELF, bytes(self_data))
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
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_d1d8_countdown_bits")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    rng = random.Random(0xD1D8)
    countdowns = [0, 1, -1, 2, 0x14, 0x15, 0x7FFF, -0x8000, -0x7FFF]
    # Every combination of the four decisive bits, with the other bits randomized.
    decisive = (0x00100000, 0x40, 0x80, 0x20)
    cases = []
    for mask in range(16):
        bits = 0
        for i, b in enumerate(decisive):
            if mask & (1 << i):
                bits |= b
        for c in countdowns:
            for _ in range(8):
                r29 = (rng.getrandbits(32) & ~(0x00100000 | 0xC0 | 0x20)) | bits
                cases.append((c, rng.getrandbits(32), r29, rng.getrandbits(32)))
    for _ in range(4000):
        cases.append((rng.choice(countdowns + [rng.randrange(-32768, 32768)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    for index, case in enumerate(cases):
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach D258 join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)

        setup(candidate, case)
        candidate.cpu.mem_write(INPUT, struct.pack(">III", SELF, case[1], case[2]))
        candidate.cpu.mem_write(OUTPUT, bytes(8))
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_4, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        out_r28, out_r29 = struct.unpack(">II", bytes(candidate.cpu.mem_read(OUTPUT, 8)))
        if actual_self != expected_self or out_r28 != expected_r28 or out_r29 != expected_r29:
            raise AssertionError({"case": index, "input": case,
                "diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:12],
                "r28": [hex(expected_r28), hex(out_r28)], "r29": [hex(expected_r29), hex(out_r29)]})

    source = ROOT / "research/player_combat_zero_target_d1d8_countdown_bits.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_d1d8_countdown_bits.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "routes": ["0x8004d258"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance and returned r28/r29 across the signed self+0x13A countdown decrement and the four r29 bit tests (bits 20, 6, 7, 5) that store 20 to self+0x13A, through the D258 join. All 16 combinations of the decisive bits are exercised. No calls are made on this path.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_d1d8_countdown_bits.cpp": sha(source),
            "research/player_combat_zero_target_d1d8_countdown_bits.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_d1d8_countdown_bits.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_d1d8_countdown_bits.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL D1D8 countdown-bit comparisons")


if __name__ == "__main__":
    main()
