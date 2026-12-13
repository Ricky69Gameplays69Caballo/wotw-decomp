"""Differentially verify the func_8004AFAC CBA0 timer decay path through the CC10 join."""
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

NAME = "Func8004AFACCBA0TimerDecay"
START, JOIN = 0x8004CBA0, 0x8004CC10
SELF = 0x81330000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
REPORT = ROOT / "build/research/player-combat-zero-target-cba0-timer-decay-verification.json"
CONSTANT_ADDRESSES = (0x800F4AD0, 0x800F4AE0)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    timer_bits, flag, r28, r29, seed = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x14, timer_bits)
    self_data[0x41] = flag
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
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_cba0_timer_decay")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    # Float bit patterns: zeros, one-unit steps around 1.0, subnormals, specials.
    timers = [0x00000000, 0x80000000, 0x3F800000, 0xBF800000, 0x40000000, 0x3F000000,
              0x3F7FFFFF, 0x3F800001, 0x7FC00000, 0x7F800000, 0xFF800000,
              0x00000001, 0x80000001, 0x41200000, 0x40400000]
    flags = [0, 1, 2, 0xFF]
    rng = random.Random(0xCBA0)
    cases = []
    for timer in timers:
        for flag in flags:
            for r28, r29 in ((0, 0), (0xCAFEBABE, 0x12345678), (0xFFFFFFFF, 0xFFFFFFFF)):
                cases.append((timer, flag, r28, r29, rng.getrandbits(32)))
    for _ in range(4000):
        timer = rng.choice(timers + [rng.getrandbits(32)])
        cases.append((timer, rng.choice(flags + [rng.randrange(256)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    for index, case in enumerate(cases):
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach CC10 join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)

        setup(candidate, case)
        candidate.cpu.mem_write(INPUT, struct.pack(">III", SELF, case[2], case[3]))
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

    source = ROOT / "research/player_combat_zero_target_cba0_timer_decay.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_cba0_timer_decay.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "routes": ["0x8004cc10"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance and returned r28/r29 across the CBA0 positive-timer decrement, the post-decrement r29 flag bits 0x800/0x1000, and the 0x41 flag clear, through the CC10 join. No calls are made on this path.",
        "dependencies": [],
        "constants_from_dol": {hex(a): dol.read(a, 4).hex() for a in CONSTANT_ADDRESSES},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_cba0_timer_decay.cpp": sha(source),
            "research/player_combat_zero_target_cba0_timer_decay.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_cba0_timer_decay.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_cba0_timer_decay.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL CBA0 timer-decay comparisons")


if __name__ == "__main__":
    main()
