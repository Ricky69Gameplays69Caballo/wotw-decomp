"""Differentially verify the func_8004AFAC CA30 table/reroll gate through the CBA0 join."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_21, UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACCA30RerollGate"
START, JOIN, RAND = 0x8004CA30, 0x8004CBA0, 0x800827AC
SELF, BASE21 = 0x81330000, 0x81400000
GLOBAL = BASE21 - 0x7828
TABLE = 0x8017D03C
FPS = 0x800FC960
INPUT, OUTPUT = 0x81D00000, 0x81D10000
REPORT = ROOT / "build/research/player-combat-zero-target-ca30-reroll-gate-verification.json"
CONSTANT_ADDRESSES = (0x800F4B20, 0x800F4B4C)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    (timer_bits, flag, threshold, offset, ply_bits, fps, global_value, table_value,
     stack_word, r28, r29, seed) = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x14, timer_bits)
    struct.pack_into(">I", self_data, 0x8C, ply_bits)
    self_data[0x41] = flag
    self_data[0x2E2] = threshold & 0xFF
    self_data[0x2E3] = offset & 0xFF
    cpu.mem_write(SELF, bytes(self_data))
    cpu.mem_write(GLOBAL, struct.pack(">i", global_value))
    cpu.mem_write(FPS, struct.pack(">I", fps))
    cpu.mem_write(STACK + 0x8C, struct.pack(">I", stack_word))
    cpu.mem_write(TABLE + stack_word + 0xB, bytes([table_value]))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_21, BASE21)
    cpu.reg_write(UC_PPC_REG_28, r28)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_ca30_reroll_gate")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    draws = {"values": [], "index": 0}

    def hook_rng(cpu, address, size, data):
        if address == RAND:
            i = draws["index"]
            if i >= len(draws["values"]):
                raise AssertionError("unexpected RNG call")
            cpu.reg_write(UC_PPC_REG_0 + 3, draws["values"][i])
            draws["index"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_rng)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    rng = random.Random(0xCA30)
    timers = [0x00000000, 0x3F800000, 0xBF800000, 0x41F00000, 0x42480000, 0x7FC00000,
              0x7F800000, 0x80000000, 0x40000000]
    plies = [0x41EFFFFF, 0x41F00000, 0x41F00001, 0x7FC00000, 0xC0A00000, 0x00000000,
             0x3F800000]
    flags = [0, 1, 2, 0xFF]
    thresholds = [0, 1, 2, 50, 99, 100, 127, 128, 255]
    offsets = [-128, -1, 0, 7, 127]
    fps_values = [0, 1, 30, 60, 255, 0xFFFFFFFF]
    stack_words = [0, 0x10, 0x40, 0x123, 0x7F00]
    cases = []
    for timer in timers:
        for ply in plies:
            for flag in flags:
                for table_value in (0, 1, 0x80):
                    cases.append((timer, flag, rng.choice(thresholds), rng.choice(offsets),
                                  ply, rng.choice(fps_values), rng.choice((0, 1, -1, 5)),
                                  table_value, rng.choice(stack_words),
                                  rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))
    for _ in range(4000):
        cases.append((rng.choice(timers + [rng.getrandbits(32)]),
                      rng.choice(flags + [rng.randrange(256)]),
                      rng.randrange(256), rng.choice(offsets + [rng.randrange(-128, 128)]),
                      rng.choice(plies + [rng.getrandbits(32)]),
                      rng.choice(fps_values + [rng.getrandbits(32)]),
                      rng.choice((0, 1, -1, rng.getrandbits(31))),
                      rng.choice((0, 1, 0x80, rng.getrandbits(8))),
                      rng.choice(stack_words + [rng.randrange(0x10000)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    roll_pairs = [(0, 0), (99, 49), (100, 0), (32767, 32767), (1, 99), (1234, 10000)]
    histogram = {0: 0, 1: 0, 2: 0}
    for index, case in enumerate(cases):
        rolls = roll_pairs[index % len(roll_pairs)] if index < 1000 else (
            rng.randrange(32768), rng.randrange(32768))
        draws["values"] = list(rolls); draws["index"] = 0
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach CBA0 join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        used_draws = draws["index"]
        draws["index"] = 0
        histogram[used_draws] += 1

        setup(candidate, case)
        candidate.cpu.mem_write(INPUT, struct.pack(">IIIII", SELF, BASE21,
                                                   case[9], case[10], case[8]))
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

    source = ROOT / "research/player_combat_zero_target_ca30_reroll_gate.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_ca30_reroll_gate.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "rng_draw_histogram": {str(k): v for k, v in histogram.items()},
        "routes": ["0x8004cba0"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance, returned r28/r29 and rand draw count across the CA30 table-byte gate, the 0x41/0x8C gates, the two-roll threshold branch with the 0x41 set and 0x400 flag, the timer reroll store, and the failed-roll 0x41=2 timer store, through the CBA0 join. Caller stack word at 0x8C(r1) and the global at r21-0x7828 are supplied as inputs.",
        "dependencies": [{"name": "rand", "address": "0x800827AC", "treatment": "deterministic values intercepted identically at the call boundary"},
            {"name": "u8FramesPerSecond", "address": "0x800FC960", "treatment": "read from the verifier-written fixture in both executions"}],
        "constants_from_dol": {hex(a): dol.read(a, 4).hex() for a in CONSTANT_ADDRESSES},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_ca30_reroll_gate.cpp": sha(source),
            "research/player_combat_zero_target_ca30_reroll_gate.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_ca30_reroll_gate.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_ca30_reroll_gate.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL CA30 reroll-gate comparisons")


if __name__ == "__main__":
    main()
