"""Differentially verify the func_8004AFAC D000 frand-scale block through the D0EC join."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_FPR1, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACD000FrandScale"
START, JOIN = 0x8004D000, 0x8004D0EC
FRAND_CALL = 0x8004D08C
SELF, PLAYER = 0x81330000, 0x81430000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
FPS = 0x800FC960
REPORT = ROOT / "build/research/player-combat-zero-target-d000-frand-scale-verification.json"
CONSTANT_ADDRESSES = (0x800F4AD0, 0x800F4AE0, 0x800F4AE4, 0x800F4B28, 0x800F4B48)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def branch_target(dol, address):
    """Decode the absolute target of a PowerPC 'bl' from DOL bytes."""
    word = struct.unpack(">I", dol.read(address, 4))[0]
    if (word >> 26) != 18 or (word & 3) != 1:
        raise AssertionError(f"not a bl at {address:#x}: {word:#010x}")
    offset = word & 0x03FFFFFC
    if offset & 0x02000000:
        offset -= 0x04000000
    return (address + offset) & 0xFFFFFFFF


def float_bits_to_fpr(bits):
    """Single-precision bits -> the double-precision image held in an FPR."""
    value = struct.unpack(">f", struct.pack(">I", bits & 0xFFFFFFFF))[0]
    return struct.unpack(">Q", struct.pack(">d", value))[0]


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    (word300, value_2cc, value_8c, d8, b36c, ae, h873c, fps, r28, r29, seed) = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    struct.pack_into(">I", self_data, 0x300, word300)
    struct.pack_into(">I", self_data, 0x2CC, value_2cc)
    struct.pack_into(">I", self_data, 0x8C, value_8c)
    cpu.mem_write(SELF, bytes(self_data))
    player = bytearray(rng.getrandbits(8) for _ in range(0xB370))
    struct.pack_into(">I", player, 0x87D8, d8)
    player[0xB36C] = b36c
    player[0x87AE] = ae
    struct.pack_into(">H", player, 0x873C, h873c)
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
    frand_target = branch_target(dol, FRAND_CALL)
    if frand_target != 0x80004B70:
        raise AssertionError({"DUN_frand target mismatch": hex(frand_target)})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_d000_frand_scale")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    draws = {"values": [], "index": 0}

    def hook_frand(cpu, address, size, data):
        if address == frand_target:
            if draws["index"] >= len(draws["values"]):
                raise AssertionError("unexpected DUN_frand call")
            cpu.reg_write(UC_PPC_REG_FPR1, float_bits_to_fpr(draws["values"][draws["index"]]))
            draws["index"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_frand)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    rng = random.Random(0xD000)
    f2cc_values = [0x00000000, 0x80000000, 0xBF800000, 0x40000000, 0x3F800000, 0x7FC00000,
                   0x7F800000, 0xFF800000, 0xBF000000, 0xC0000000]
    f8c_values = [0x42480000, 0x4247FFFF, 0x42480001, 0x7FC00000, 0x7F800000, 0x41200000]
    frand_values = [0x3F000000, 0x00000000, 0x3F7FFFFF, 0x3E800000, 0x3DCCCCCD]
    h873c_values = [0x0800, 0x0000, 0xFFFF, 0x0801, 0x07FF]
    fps_values = [0, 1, 30, 60, 255, 0x01000000, 0xFFFFFFFF]
    cases = []
    for word300 in (0, 1, 0x80000000):
        for v2cc in f2cc_values:
            for v8c in f8c_values:
                for d8 in (0, 1):
                    for b36c in (0, 2):
                        for ae in (0x63, 0x62):
                            for h in h873c_values:
                                cases.append((word300, v2cc, v8c, d8, b36c, ae, h,
                                              fps_values[len(cases) % len(fps_values)],
                                              rng.getrandbits(32), rng.getrandbits(32),
                                              rng.getrandbits(32)))
    for _ in range(4000):
        cases.append((rng.choice((0, 1, 0x80000000, rng.getrandbits(32))),
                      rng.choice(f2cc_values + [rng.getrandbits(32)]),
                      rng.choice(f8c_values + [rng.getrandbits(32)]),
                      rng.choice((0, 1, rng.getrandbits(32))),
                      rng.choice((0, 1, 2, 3, rng.getrandbits(8))),
                      rng.choice((0x63, 0x63, 0x62, rng.getrandbits(8))),
                      rng.choice(h873c_values + [rng.getrandbits(16)]),
                      rng.choice(fps_values + [rng.getrandbits(32)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    # Targeted batch: every gate open, so the DUN_frand branch is reached.
    for _ in range(3000):
        cases.append((rng.choice((1, 0x80000000)), rng.choice((0xBF800000, 0xBF000000, 0xC0000000)),
                      rng.choice((0x41200000, 0x42480000 - 0x10000)), 0, 0, 0x63,
                      rng.choice((0x0800, 0x0801)),
                      rng.choice(fps_values + [rng.getrandbits(32)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    histogram = {0: 0, 1: 0}
    for index, case in enumerate(cases):
        draws["values"] = [frand_values[index % len(frand_values)]]
        draws["index"] = 0
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach D0EC join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        used = draws["index"]
        histogram[used] += 1

        draws["index"] = 0
        setup(candidate, case)
        candidate.cpu.mem_write(INPUT, struct.pack(">III", SELF, case[8], case[9]))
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

    source = ROOT / "research/player_combat_zero_target_d000_frand_scale.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_d000_frand_scale.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "rng_draw_histogram": {str(k): v for k, v in histogram.items()},
        "routes": ["0x8004d0ec"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance and returned r28/r29 across the self+0x300 gate and r29 bit-0 clear, the negative self+0x2CC branch (self+0x8C < 40.0, player+0x87D8 == 0, player+0xB36C != 2, player+0x87AE == 0x63 with r29 bit 0x40000 set, and the player+0x873C bit 0x800 gate for DUN_frand scaled by u8FramesPerSecond*15.0 with +0.5), and the nonnegative branch decrement by 1.0, through the D0EC join.",
        "dependencies": [{"name": "DUN_frand__Fv", "address": hex(frand_target),
            "treatment": "decoded from the DOL bl at 0x8004D08C and intercepted at the call boundary; float return delivered in FPR1 with deterministic values"}],
        "constants_from_dol": {hex(a): dol.read(a, 4).hex() for a in CONSTANT_ADDRESSES},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_d000_frand_scale.cpp": sha(source),
            "research/player_combat_zero_target_d000_frand_scale.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_d000_frand_scale.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_d000_frand_scale.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL D000 frand-scale comparisons")


if __name__ == "__main__":
    main()
