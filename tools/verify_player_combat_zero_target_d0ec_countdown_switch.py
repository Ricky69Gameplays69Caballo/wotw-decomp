"""Differentially verify the func_8004AFAC D0EC countdown switch through the D1D8 join."""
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

NAME = "Func8004AFACD0ECSwitch"
START, JOIN = 0x8004D0EC, 0x8004D1D8
QUERY_CALL = 0x8004D158
SELF, PLAYER = 0x81330000, 0x81430000
GAME_PTR, GAME, ENV, PROP = 0x801A5B44, 0x81380000, 0x81600000, 0x81B00000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
FLAG = 0x8017F108
REPORT = ROOT / "build/research/player-combat-zero-target-d0ec-countdown-switch-verification.json"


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


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    (word30c, b383, countdown, index, subtype, r28, r29, seed) = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    struct.pack_into(">I", self_data, 0x30C, word30c)
    struct.pack_into(">h", self_data, 0x2F4, countdown)
    cpu.mem_write(SELF, bytes(self_data))
    player = bytearray(rng.getrandbits(8) for _ in range(0xB400))
    player[0xB383] = b383
    player[0x87AE] = index
    cpu.mem_write(PLAYER, bytes(player))
    # Property table: ENV+0x3E40 + index*0x1BB0 holds the property pointer for that object.
    prop_address = PROP + 0x100 * (index % 16)
    cpu.mem_write(GAME_PTR, struct.pack(">I", GAME))
    cpu.mem_write(GAME + 0x2D87C, struct.pack(">I", ENV))
    cpu.mem_write(ENV + 0x3E40 + index * 0x1BB0, struct.pack(">I", prop_address))
    cpu.mem_write(prop_address + 0x85, bytes([subtype]))
    cpu.mem_write(FLAG, bytes(4))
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
    query_target = branch_target(dol, QUERY_CALL)
    if query_target != 0x8004577C:
        raise AssertionError({"func_8004577C target mismatch": hex(query_target)})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_d0ec_countdown_switch")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    draws = {"values": [], "index": 0}

    def hook_query(cpu, address, size, data):
        if address == query_target:
            if cpu.reg_read(UC_PPC_REG_0 + 3) != PLAYER + 0x8770:
                raise AssertionError("unexpected func_8004577C object pointer")
            if draws["index"] >= len(draws["values"]):
                raise AssertionError("unexpected func_8004577C call")
            cpu.reg_write(UC_PPC_REG_0 + 3, draws["values"][draws["index"]] & 0xFFFFFFFF)
            draws["index"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_query)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    rng = random.Random(0xD0EC)
    word30c_values = [0, 1]
    b383_values = [8, 1, 0, 2, 0xFF]
    countdowns = [0, 1, -1, 0x7FFF, -0x8000, 0x0002, -2]
    indices = [0, 1, 2, 5, 0x62, 0x63, 0xFF]
    subtypes = [2, 1, 0, 3, 0xFF]
    results = [0, 1, 0xFFFFFFFF]
    cases = []
    for w in word30c_values:
        for b in b383_values:
            for c in countdowns:
                for idx in indices:
                    for s in subtypes:
                        cases.append((w, b, c, idx, s, rng.getrandbits(32), rng.getrandbits(32),
                                      rng.getrandbits(32)))
    for _ in range(4000):
        cases.append((rng.choice(word30c_values + [rng.getrandbits(32)]),
                      rng.choice(b383_values + [rng.getrandbits(8)]),
                      rng.choice(countdowns + [rng.randrange(-32768, 32768)]),
                      rng.choice(indices + [rng.getrandbits(8)]),
                      rng.choice(subtypes + [rng.getrandbits(8)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))
    # Targeted batch: byte 1 path with the query open, so the property-subtype branch runs.
    for _ in range(3000):
        cases.append((1, 1, rng.choice(countdowns), rng.choice((0, 1, 2, 5, 0x62, 0xFF)),
                      rng.choice((2, 2, 1, 0)), rng.getrandbits(32), rng.getrandbits(32),
                      rng.getrandbits(32)))

    histogram = {0: 0, 1: 0}
    for index, case in enumerate(cases):
        draws["values"] = [results[index % len(results)]]
        draws["index"] = 0
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach D1D8 join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        expected_flag = bytes(original.cpu.mem_read(FLAG, 4))
        used = draws["index"]
        histogram[used] += 1

        draws["index"] = 0
        setup(candidate, case)
        candidate.cpu.mem_write(FLAG, bytes(4))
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
        actual_flag = bytes(candidate.cpu.mem_read(FLAG, 4))
        if (actual_self != expected_self or out_r28 != expected_r28 or out_r29 != expected_r29
                or actual_flag != expected_flag or draws["index"] != used):
            raise AssertionError({"case": index, "input": case,
                "diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:12],
                "r28": [hex(expected_r28), hex(out_r28)], "r29": [hex(expected_r29), hex(out_r29)],
                "flag": [expected_flag.hex(), actual_flag.hex()], "calls": [used, draws["index"]]})

    source = ROOT / "research/player_combat_zero_target_d0ec_countdown_switch.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_d0ec_countdown_switch.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "rng_draw_histogram": {str(k): v for k, v in histogram.items()},
        "routes": ["0x8004d1d8"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance, returned r28/r29 and the 0x8017F108 flag across the self+0x30C gate, the player+0xB383 == 8 halfword countdown with the zero-store flag and decrement, and the player+0xB383 == 1 path with player+0x87AE != 0x63, the func_8004577C query and the property-subtype == 2 r29 clears (0x00100000 and 0x4000), through the D1D8 join.",
        "dependencies": [
            {"name": "func_8004577C", "address": "0x8004577C",
             "treatment": "decoded from the DOL bl at 0x8004D158 and intercepted at the call boundary; object pointer player+0x8770 asserted; deterministic return values"},
            {"name": "game global and property table", "address": "0x801A5B44",
             "treatment": "verifier-written pointers to a fixture environment and property records; the property pointer for the chosen object index is written per case"}],
        "constants_from_dol": {},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_d0ec_countdown_switch.cpp": sha(source),
            "research/player_combat_zero_target_d0ec_countdown_switch.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_d0ec_countdown_switch.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_d0ec_countdown_switch.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL D0EC countdown-switch comparisons")


if __name__ == "__main__":
    main()
