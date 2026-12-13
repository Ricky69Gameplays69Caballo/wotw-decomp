"""Differentially verify the C8B4 sentinel action-timer path through the CA30 join."""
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

NAME = "Func8004AFACC8B4SentinelTimer"
START, JOIN, RAND = 0x8004C8B4, 0x8004CA30, 0x800827AC
SELF, PLAYER, BASE21 = 0x81330000, 0x81430000, 0x81400000
GLOBAL = BASE21 - 0x4CFC
INPUT, OUTPUT = 0x81D00000, 0x81D10000
FPS = 0x800FC960
REPORT = ROOT / "build/research/player-combat-zero-target-c8b4-sentinel-timer-verification.json"
CONSTANT_ADDRESSES = (0x800F4AE8, 0x800F4AD0, 0x800F4B04, 0x800F4B44, 0x800F4AE0, 0x800F4B48, 0x800F4B20)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    timer, y_bits, thr, player_bits, global_bits, fps, seed, r28, r29 = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    struct.pack_into(">I", self_data, 0x3C, timer)
    struct.pack_into(">I", self_data, 0x94, y_bits)
    self_data[0x2F0] = thr & 0xFF
    cpu.mem_write(SELF, bytes(self_data))
    player = bytearray(rng.getrandbits(8) for _ in range(0xB308))
    struct.pack_into(">I", player, 0xB304, player_bits)
    player[0x87AE] = 0x63
    cpu.mem_write(PLAYER, bytes(player))
    cpu.mem_write(GLOBAL, struct.pack(">I", global_bits))
    cpu.mem_write(FPS, struct.pack(">I", fps))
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
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_c8b4_sentinel_timer")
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

    # IEEE-754 bit patterns: sentinel, zeros, thresholds, neighbors, specials.
    timers = [0xBF800000, 0x00000000, 0x80000000, 0x3F800000, 0xC0000000,
              0x7FC00000, 0x7F800000, 0xFF800000, 0x3F7FFFFF, 0xBF7FFFFF]
    ys = [0x41C80000, 0x41C7FFFF, 0x41C80001, 0x42480000, 0x4247FFFF, 0x42480001,
          0x00000000, 0x7FC00000, 0x7F800000, 0xBF800000]
    floats = [0x00000000, 0x3F800000, 0xBF800000, 0x40000000, 0x7FC00000,
              0x7F800000, 0xFF800000, 0x3F000000, 0xC0A00000]
    thresholds = [-128, -1, 0, 1, 47, 99, 127]
    fps_values = [0, 1, 30, 60, 255, 0xFFFFFFFF]
    rng = random.Random(0xC8B4)
    cases = []
    for timer in timers:
        for y in ys:
            for thr in thresholds:
                for player in floats[:5]:
                    for global_value in floats[:5]:
                        cases.append((timer, y, thr, player, global_value,
                                      fps_values[len(cases) % len(fps_values)],
                                      rng.getrandbits(32),
                                      rng.getrandbits(32), rng.getrandbits(32)))
    for _ in range(3000):
        timer = rng.choice(timers + [rng.getrandbits(32)])
        y = rng.choice(ys + [rng.getrandbits(32)])
        cases.append((timer, y, rng.randrange(-128, 128),
                      rng.choice(floats + [rng.getrandbits(32)]),
                      rng.choice(floats + [rng.getrandbits(32)]),
                      rng.choice(fps_values + [rng.getrandbits(32)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))
    # Targeted batch: sentinel timer, both gates passable, so the store branch is exercised.
    for _ in range(2000):
        y_bits = rng.choice(ys[:7] + [rng.getrandbits(32) & 0x7FFFFFFF])
        cases.append((0xBF800000, y_bits, rng.randrange(-128, 128),
                      0x41000000 + rng.getrandbits(20), rng.choice((0xBF800000, 0x3F000000, rng.getrandbits(32))),
                      rng.choice(fps_values), rng.getrandbits(32),
                      rng.getrandbits(32), rng.getrandbits(32)))
    roll_pairs = [(0, 0), (99, 100), (199, 200), (32767, 32767), (100, 1),
                  (1234, 10000)]
    counted = []
    for index, case in enumerate(cases):
        rolls = roll_pairs[index % len(roll_pairs)] if index < 1000 else (
            rng.randrange(32768), rng.randrange(32768))
        draws["values"] = list(rolls); draws["index"] = 0
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach CA30 join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        used_draws = draws["index"]
        draws["index"] = 0
        setup(candidate, case)
        candidate.cpu.mem_write(OUTPUT, bytes(8))
        candidate.cpu.mem_write(INPUT, struct.pack(">IIII", SELF, BASE21, case[7], case[8]))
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
        counted.append(used_draws)

    source = ROOT / "research/player_combat_zero_target_c8b4_sentinel_timer.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_c8b4_sentinel_timer.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "rng_draw_histogram": {str(n): counted.count(n) for n in (0, 1, 2)},
        "routes": ["0x8004ca30"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance, returned r28/r29 and rand draw count across the C8B4 sentinel action-timer branch, both random threshold gates, the zero-timer flag branch and the timer decrement branch, through the CA30 join. Entry gating from C898 is not repeated here.",
        "dependencies": [{"name": "rand", "address": "0x800827AC", "treatment": "deterministic values intercepted identically at the call boundary"},
            {"name": "u8FramesPerSecond", "address": "0x800FC960", "treatment": "read from the verifier-written fixture in both executions"}],
        "constants_from_dol": {hex(a): dol.read(a, 4).hex() for a in CONSTANT_ADDRESSES},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_c8b4_sentinel_timer.cpp": sha(source),
            "research/player_combat_zero_target_c8b4_sentinel_timer.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_c8b4_sentinel_timer.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_c8b4_sentinel_timer.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL C8B4 sentinel-timer comparisons")


if __name__ == "__main__":
    main()
