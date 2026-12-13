"""Differentially verify the func_8004AFAC CD38 player gates and action flag through the CDE8 join."""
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

NAME = "Func8004AFACCD38ActionFlags"
START, JOIN = 0x8004CD38, 0x8004CDE8
CARRIED_CALL, RANDOM_CALL = 0x8004CDA4, 0x8004CDB8
SELF, PLAYER, BASE21 = 0x81330000, 0x81430000, 0x81400000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
REPORT = ROOT / "build/research/player-combat-zero-target-cd38-action-flags-verification.json"
CONSTANT_ADDRESSES = (0x800F4B50, 0x800F4B44, 0x800F4B04)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def branch_target(dol, address):
    """Decode the absolute target of a PowerPC 'bl' (opcode 18, AA=0, LK=1) from DOL bytes."""
    word = struct.unpack(">I", dol.read(address, 4))[0]
    if (word >> 26) != 18 or (word & 3) != 1:
        raise AssertionError(f"not a bl at {address:#x}: {word:#010x}")
    offset = word & 0x03FFFFFC
    if offset & 0x02000000:
        offset -= 0x04000000
    return (address + offset) & 0xFFFFFFFF


def neighbours(bits):
    """Return the float bit pattern and its adjacent representable values."""
    return [bits, (bits + 1) & 0xFFFFFFFF, (bits - 1) & 0xFFFFFFFF]


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    (p87d4, count, p87ad, pb36c, self90, p87e0, word8738, r28, r29, seed) = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    struct.pack_into(">I", self_data, 0x90, self90)
    cpu.mem_write(SELF, bytes(self_data))
    player = bytearray(rng.getrandbits(8) for _ in range(0xB370))
    struct.pack_into(">I", player, 0x87D4, p87d4)
    struct.pack_into(">I", player, 0x87D8, count)
    player[0x87AD] = p87ad
    player[0xB36C] = pb36c
    struct.pack_into(">I", player, 0x87E0, p87e0)
    struct.pack_into(">I", player, 0x8738, word8738)
    cpu.mem_write(PLAYER, bytes(player))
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
    carried_target = branch_target(dol, CARRIED_CALL)
    random_target = branch_target(dol, RANDOM_CALL)
    if random_target != 0x80004C18:
        raise AssertionError({"DUN_RandomNumber target mismatch": hex(random_target)})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_cd38_action_flags")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    draws = {"carried": [], "random": [], "ci": 0, "ri": 0}

    def hook_calls(cpu, address, size, data):
        if address == carried_target:
            if cpu.reg_read(UC_PPC_REG_0 + 3) != (BASE21 - 0x7890) & 0xFFFFFFFF:
                raise AssertionError("unexpected IsCarriedObjWeapon object pointer")
            if draws["ci"] >= len(draws["carried"]):
                raise AssertionError("unexpected IsCarriedObjWeapon call")
            cpu.reg_write(UC_PPC_REG_0 + 3, draws["carried"][draws["ci"]] & 0xFFFFFFFF)
            draws["ci"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        elif address == random_target:
            if (cpu.reg_read(UC_PPC_REG_0 + 3), cpu.reg_read(UC_PPC_REG_0 + 4)) != (0, 1000):
                raise AssertionError("unexpected DUN_RandomNumber arguments")
            if draws["ri"] >= len(draws["random"]):
                raise AssertionError("unexpected DUN_RandomNumber call")
            cpu.reg_write(UC_PPC_REG_0 + 3, draws["random"][draws["ri"]] & 0xFFFFFFFF)
            draws["ri"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_calls)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    k_b50, k_b44, k_b04 = (struct.unpack(">I", dol.read(a, 4))[0] for a in CONSTANT_ADDRESSES)
    rng = random.Random(0xCD38)
    p87d4_values = neighbours(k_b50) + [0x00000000, 0x7FC00000, 0x7F800000, 0xC0000000,
                                        rng.getrandbits(32)]
    self90_values = neighbours(k_b44) + [0x7FC00000, 0x7F800000, 0x00000000, rng.getrandbits(32)]
    p87e0_values = neighbours(k_b04) + [0x7FC00000, 0x7F800000, 0x00000000, rng.getrandbits(32)]
    counts = [0, 1, 0xFFFFFFFF]
    flags_b = [0, 1, 2, 3]
    carried_values = [0, 1, 0xFFFFFFFF]
    random_values = [0, 1, 3, 4, 1000, 0xFFFFFFFB, rng.randrange(0, 1001)]
    cases = []
    for _ in range(12000):
        cases.append((rng.choice(p87d4_values), rng.choice(counts), rng.choice((0, 1)),
                      rng.choice(flags_b), rng.choice(self90_values), rng.choice(p87e0_values),
                      rng.choice((0, 0x10, 0x20, rng.getrandbits(32))),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    # Targeted batch: gates open, so the IsCarriedObjWeapon and DUN_RandomNumber branches are reached.
    open_p87d4 = [0x00000000, 0x3F800000, 0xC0000000, neighbours(k_b50)[2]]
    open_self90 = [0x42700000, 0x42700001, 0x42C80000, 0x7F7FFFFF]
    open_p87e0 = [0x41D00000, 0x41C80001, 0x42C80000]
    for _ in range(6000):
        cases.append((rng.choice(open_p87d4), 0, 0, rng.choice((0, 1, 3)),
                      rng.choice(open_self90), rng.choice(open_p87e0),
                      rng.choice((0, 0x10, 0x20, rng.getrandbits(32))),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    histogram = {"carried": {0: 0, 1: 0}, "random": {0: 0, 1: 0}}
    for index, case in enumerate(cases):
        carried_value = carried_values[index % len(carried_values)]
        random_value = random_values[index % len(random_values)]
        draws["carried"] = [carried_value]
        draws["random"] = [random_value]
        draws["ci"] = 0
        draws["ri"] = 0
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach CDE8 join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        used_carried, used_random = draws["ci"], draws["ri"]
        histogram["carried"][used_carried] += 1
        histogram["random"][used_random] += 1

        draws["ci"] = 0
        draws["ri"] = 0
        setup(candidate, case)
        candidate.cpu.mem_write(INPUT, struct.pack(">IIII", SELF, BASE21, case[7], case[8]))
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
                or (draws["ci"], draws["ri"]) != (used_carried, used_random)):
            raise AssertionError({"case": index, "input": case,
                "r28": [hex(expected_r28), hex(out_r28)], "r29": [hex(expected_r29), hex(out_r29)],
                "calls": [[used_carried, used_random], [draws["ci"], draws["ri"]]]})

    source = ROOT / "research/player_combat_zero_target_cd38_action_flags.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_cd38_action_flags.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "routes": ["0x8004cde8"], "calls_compared": {NAME: len(cases)},
        "call_histograms": histogram,
        "scope": "Compares the full 0x400-byte instance and returned r28/r29 across the player float < 70.0, count == 0, 0x87AD == 0, 0xB36C != 2, self+0x90 > 50.0 and player+0x87E0 > 25.0 gates; IsCarriedObjWeapon == 0; DUN_RandomNumber(0,1000) <= 3; player+0x8738 bit 0x10 clear; and the r29 0x00010000 store, through the CDE8 join.",
        "dependencies": [
            {"name": "IsCarriedObjWeapon__13CPlayerObject", "address": hex(carried_target),
             "treatment": "decoded from the DOL bl at 0x8004CDA4 and intercepted at the call boundary; object pointer r21-0x7890 asserted; deterministic return values"},
            {"name": "DUN_RandomNumber__Fii", "address": "0x80004C18",
             "treatment": "decoded from the DOL bl at 0x8004CDB8 and intercepted at the call boundary; arguments (0,1000) asserted"}],
        "constants_from_dol": {hex(a): dol.read(a, 4).hex() for a in CONSTANT_ADDRESSES},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_cd38_action_flags.cpp": sha(source),
            "research/player_combat_zero_target_cd38_action_flags.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_cd38_action_flags.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_cd38_action_flags.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL CD38 action-flag comparisons")


if __name__ == "__main__":
    main()
