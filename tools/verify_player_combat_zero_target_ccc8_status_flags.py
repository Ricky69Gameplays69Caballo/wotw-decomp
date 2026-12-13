"""Differentially verify the func_8004AFAC CCC8 player-state gate and status flags through the CD38 join."""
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

NAME = "Func8004AFACCCC8StatusFlags"
START, JOIN = 0x8004CCC8, 0x8004CD38
SELF, PLAYER = 0x81330000, 0x81430000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
REPORT = ROOT / "build/research/player-combat-zero-target-ccc8-status-flags-verification.json"
CONSTANT_ADDRESSES = (0x800F4AF8, 0x800F4B44)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    player_bits, player_count, self_8c, flag_30c, flag_308, r28, r29, seed = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    struct.pack_into(">I", self_data, 0x8C, self_8c)
    struct.pack_into(">I", self_data, 0x30C, flag_30c)
    struct.pack_into(">I", self_data, 0x308, flag_308)
    cpu.mem_write(SELF, bytes(self_data))
    player = bytearray(rng.getrandbits(8) for _ in range(0x87E0))
    struct.pack_into(">I", player, 0x87D4, player_bits)
    struct.pack_into(">I", player, 0x87D8, player_count)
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
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_ccc8_status_flags")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    rng = random.Random(0xCCC8)
    player_floats = [0x42C80000, 0x42C7FFFF, 0x42C80001, 0x7FC00000, 0x00000000,
                     0x7F800000, 0x3F800000]
    player_counts = [0, 1, 0xFFFFFFFF]
    self_floats = [0x42480000, 0x4247FFFF, 0x42480001, 0x7FC00000, 0x7F800000, 0x41000000,
                   0x42C80000]
    flags = [0, 1, 0x80000000]
    cases = []
    for pf in player_floats:
        for pc in player_counts:
            for sf in self_floats:
                for f30c in flags:
                    for f308 in flags:
                        cases.append((pf, pc, sf, f30c, f308,
                                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))
    for _ in range(4000):
        cases.append((rng.choice(player_floats + [rng.getrandbits(32)]),
                      rng.choice(player_counts + [rng.getrandbits(32)]),
                      rng.choice(self_floats + [rng.getrandbits(32)]),
                      rng.choice(flags + [rng.getrandbits(32)]),
                      rng.choice(flags + [rng.getrandbits(32)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    for index, case in enumerate(cases):
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach CD38 join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)

        setup(candidate, case)
        candidate.cpu.mem_write(INPUT, struct.pack(">III", SELF, case[5], case[6]))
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
                "r28": [hex(expected_r28), hex(out_r28)], "r29": [hex(expected_r29), hex(out_r29)]})

    source = ROOT / "research/player_combat_zero_target_ccc8_status_flags.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_ccc8_status_flags.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "routes": ["0x8004cd38"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance and returned r28/r29 across the player float == 100.0 and count == 0 gate, the self+0x8C > 50.0 gate, the 0x30C zero branch setting r29 bit 0x8000, and the 0x30C-nonzero/0x308-zero branch setting r28 bit 0x40, through the CD38 join. No calls are made on this path.",
        "dependencies": [],
        "constants_from_dol": {hex(a): dol.read(a, 4).hex() for a in CONSTANT_ADDRESSES},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_ccc8_status_flags.cpp": sha(source),
            "research/player_combat_zero_target_ccc8_status_flags.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_ccc8_status_flags.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_ccc8_status_flags.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL CCC8 status-flag comparisons")


if __name__ == "__main__":
    main()
