"""Differentially verify the func_8004AFAC D378 magnitude operands through the D3FC join."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_21,
    UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_FPR1, UC_PPC_REG_FPR30,
    UC_PPC_REG_FPR31, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACD378MagnitudeOperands"
START, JOIN = 0x8004D378, 0x8004D3FC
MAGNITUDE_CALL, CARRIED_CALL = 0x8004D390, 0x8004D3C8
SELF, PLAYER = 0x81330000, 0x81430000
BASE21 = 0x81400000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
REPORT = ROOT / "build/research/player-combat-zero-target-d378-magnitude-operands-verification.json"
CONSTANT_ADDRESSES = (0x800F4B5C, 0x800F4B3C, 0x800F4B40, 0x800F4B60)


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
    value = struct.unpack(">f", struct.pack(">I", bits & 0xFFFFFFFF))[0]
    return struct.unpack(">Q", struct.pack(">d", value))[0]


def fpr_to_float_bits(fpr):
    value = struct.unpack(">d", struct.pack(">Q", fpr))[0]
    return struct.unpack(">I", struct.pack(">f", value))[0]


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    (self_global, player_afd0, global_5030, stack74, stack78, r14, r28, r29, seed) = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    cpu.mem_write(SELF, bytes(self_data))
    player = bytearray(rng.getrandbits(8) for _ in range(0xB000))
    struct.pack_into(">I", player, 0xAFD0, player_afd0)
    cpu.mem_write(PLAYER, bytes(player))
    cpu.mem_write(BASE21 - 0x5030, struct.pack(">I", global_5030))
    cpu.mem_write(BASE21 - 0x78C4, struct.pack(">H", self_global & 0xFFFF))
    cpu.mem_write(STACK + 0x74, struct.pack(">I", stack74))
    cpu.mem_write(STACK + 0x78, struct.pack(">I", stack78))
    cpu.mem_write(STACK + 8, bytes(rng.getrandbits(8) for _ in range(12)))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_28, r28)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_21, BASE21)
    cpu.reg_write(UC_PPC_REG_0 + 14, r14)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    magnitude_target = branch_target(dol, MAGNITUDE_CALL)
    carried_target = branch_target(dol, CARRIED_CALL)
    if magnitude_target != 0x800037C0:
        raise AssertionError({"MATHS_VectorMagnitude target mismatch": hex(magnitude_target)})
    if carried_target != 0x800457A4:
        raise AssertionError({"IsCarriedObjWeapon target mismatch": hex(carried_target)})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_d378_magnitude_operands")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    draws = {"mag": [], "mi": 0, "carried": [], "ci": 0}

    def hook_calls(cpu, address, size, data):
        if address == magnitude_target:
            if cpu.reg_read(UC_PPC_REG_0 + 3) != STACK + 8:
                raise AssertionError("unexpected MATHS_VectorMagnitude argument")
            if draws["mi"] >= len(draws["mag"]):
                raise AssertionError("unexpected MATHS_VectorMagnitude call")
            cpu.reg_write(UC_PPC_REG_FPR1, float_bits_to_fpr(draws["mag"][draws["mi"]]))
            draws["mi"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        elif address == carried_target:
            if cpu.reg_read(UC_PPC_REG_0 + 3) != PLAYER + 0x8770:
                raise AssertionError("unexpected IsCarriedObjWeapon object pointer")
            if draws["ci"] >= len(draws["carried"]):
                raise AssertionError("unexpected IsCarriedObjWeapon call")
            cpu.reg_write(UC_PPC_REG_0 + 3, draws["carried"][draws["ci"]] & 0xFFFFFFFF)
            draws["ci"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_calls)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    rng = random.Random(0xD378)
    globals_bits = [0x3F800000, 0x40400000, 0x00000000, 0xBF800000, 0x7FC00000, 0x42C80000]
    mag_bits = [0x3F800000, 0x00000000, 0x41200000, 0x7F800000, 0x3F000000, 0x44AF0000]
    player_bits = [0x3F000000, 0x00000000, 0x40400000, 0x42C80000, 0xBF800000]
    self_halfwords = [0xFFFF, 0x0100, 0x0000, 0xFEFF, 0x8000]
    cases = []
    for sh in self_halfwords:
        for pa in player_bits:
            for gb in globals_bits:
                for s74 in (0, 1):
                    for s78 in (0, 1):
                        for r14 in (0, 1):
                            cases.append((sh, pa, gb, s74, s78, r14,
                                          rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))
    for _ in range(4000):
        cases.append((rng.getrandbits(16), rng.choice(player_bits + [rng.getrandbits(32)]),
                      rng.choice(globals_bits + [rng.getrandbits(32)]),
                      rng.choice((0, 1, rng.getrandbits(32))), rng.choice((0, 1, rng.getrandbits(32))),
                      rng.choice((0, 1)),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    histogram = {"mag": {0: 0, 1: 0}, "carried": {0: 0, 1: 0}}
    for index, case in enumerate(cases):
        draws["mag"] = [mag_bits[index % len(mag_bits)]]
        draws["carried"] = [0 if index % 3 == 0 else 1]
        draws["mi"] = 0
        draws["ci"] = 0
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach D3FC join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_global = bytes(original.cpu.mem_read(BASE21 - 0x78C4, 2))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        expected_f31 = fpr_to_float_bits(original.cpu.reg_read(UC_PPC_REG_FPR31))
        expected_f30 = fpr_to_float_bits(original.cpu.reg_read(UC_PPC_REG_FPR30))
        used_mag, used_carried = draws["mi"], draws["ci"]
        histogram["mag"][used_mag] += 1
        histogram["carried"][used_carried] += 1

        draws["mi"] = 0
        draws["ci"] = 0
        setup(candidate, case)
        candidate.cpu.mem_write(INPUT, struct.pack(">IIIIII", SELF, BASE21, STACK, case[5],
                                                   case[6], case[7]))
        candidate.cpu.mem_write(OUTPUT, bytes(16))
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_4, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_global = bytes(candidate.cpu.mem_read(BASE21 - 0x78C4, 2))
        out = struct.unpack(">IIII", bytes(candidate.cpu.mem_read(OUTPUT, 16)))
        if (actual_self != expected_self or actual_global != expected_global
                or out[0] != expected_r28 or out[1] != expected_r29
                or out[2] != expected_f31 or out[3] != expected_f30
                or (draws["mi"], draws["ci"]) != (used_mag, used_carried)):
            raise AssertionError({"case": index, "input": case,
                "r28": [hex(expected_r28), hex(out[0])], "r29": [hex(expected_r29), hex(out[1])],
                "f31": [hex(expected_f31), hex(out[2])], "f30": [hex(expected_f30), hex(out[3])],
                "global": [expected_global.hex(), actual_global.hex()],
                "calls": [[used_mag, used_carried], [draws["mi"], draws["ci"]]]})

    source = ROOT / "research/player_combat_zero_target_d378_magnitude_operands.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_d378_magnitude_operands.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "call_histograms": histogram,
        "routes": ["0x8004d3fc"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance, the r21-0x78C4 halfword with bit 0x100 cleared, r28/r29 (unchanged), and the f31 and f30 bit patterns that feed the D3FC comparison, across the MATHS_VectorMagnitude result, the r14 and stack-word gates, the player/global float subtractions, and the IsCarriedObjWeapon-selected f30 constant, through the D3FC join.",
        "dependencies": [
            {"name": "MATHS_VectorMagnitude", "address": hex(magnitude_target),
             "treatment": "decoded from the DOL bl at 0x8004D390 and intercepted at the call boundary; argument stack+8 asserted; float return delivered in FPR1"},
            {"name": "IsCarriedObjWeapon__13CPlayerObject", "address": "0x800457A4",
             "treatment": "decoded from the DOL bl at 0x8004D3C8 and intercepted at the call boundary; object pointer player+0x8770 asserted; deterministic return values"}],
        "constants_from_dol": {hex(a): dol.read(a, 4).hex() for a in CONSTANT_ADDRESSES},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_d378_magnitude_operands.cpp": sha(source),
            "research/player_combat_zero_target_d378_magnitude_operands.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_d378_magnitude_operands.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_d378_magnitude_operands.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL D378 magnitude-operand comparisons")


if __name__ == "__main__":
    main()
