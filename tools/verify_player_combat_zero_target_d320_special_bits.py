"""Differentially verify the func_8004AFAC D320 special-bit block through the D378 join."""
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

NAME = "Func8004AFACD320SpecialBits"
START, JOIN = 0x8004D320, 0x8004D378
SELF, PLAYER = 0x81330000, 0x81430000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
REPORT = ROOT / "build/research/player-combat-zero-target-d320-special-bits-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    halfword, r28, r29, seed = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    cpu.mem_write(SELF, bytes(self_data))
    player = bytearray(rng.getrandbits(8) for _ in range(0x8800))
    struct.pack_into(">H", player, 0x873C, halfword)
    cpu.mem_write(PLAYER, bytes(player))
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
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_d320_special_bits")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    rng = random.Random(0xD320)
    halfwords = [0x0000, 0xFFFF, 0x0001, 0x8000]
    cases = []
    for hw in halfwords:
        for bits in range(16):
            r29 = rng.getrandbits(32) & ~0x000E0 & ~0x80000
            r29 |= (0x00080000 if bits & 1 else 0) | (0x20 if bits & 2 else 0) | \
                   (0x40 if bits & 4 else 0) | (0x80 if bits & 8 else 0)
            for _ in range(8):
                cases.append((hw, rng.getrandbits(32), r29 | (rng.getrandbits(32) & 0x000E0), rng.getrandbits(32)))
    for _ in range(4000):
        cases.append((rng.getrandbits(16), rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    for index, case in enumerate(cases):
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach D378 join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_player = bytes(original.cpu.mem_read(PLAYER + 0x873C, 2))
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
        actual_player = bytes(candidate.cpu.mem_read(PLAYER + 0x873C, 2))
        out_r28, out_r29 = struct.unpack(">II", bytes(candidate.cpu.mem_read(OUTPUT, 8)))
        if (actual_self != expected_self or actual_player != expected_player
                or out_r28 != expected_r28 or out_r29 != expected_r29):
            raise AssertionError({"case": index, "input": case,
                "r28": [hex(expected_r28), hex(out_r28)], "r29": [hex(expected_r29), hex(out_r29)],
                "player873c": [expected_player.hex(), actual_player.hex()]})

    source = ROOT / "research/player_combat_zero_target_d320_special_bits.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_d320_special_bits.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "routes": ["0x8004d378"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance, the player halfword at +0x873C, and returned r28/r29 across the unconditional zeroing of player+0x873C and the r29 bit-19 gate that clears r29 bits 0x20, 0x40 and 0x80, through the D378 join. No calls are made on this path.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_d320_special_bits.cpp": sha(source),
            "research/player_combat_zero_target_d320_special_bits.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_d320_special_bits.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_d320_special_bits.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL D320 special-bit comparisons")


if __name__ == "__main__":
    main()
