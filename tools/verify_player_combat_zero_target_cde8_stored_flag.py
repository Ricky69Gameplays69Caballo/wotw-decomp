"""Differentially verify the func_8004AFAC CDE8 stored-flag block through the CE3C join."""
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

NAME = "Func8004AFACCDE8StoredFlag"
START, JOIN = 0x8004CDE8, 0x8004CE3C
QUERY_CALL = 0x8004CE0C
SELF, PLAYER = 0x81330000, 0x81430000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
REPORT = ROOT / "build/research/player-combat-zero-target-cde8-stored-flag-verification.json"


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
    stored, player_byte, r28, r29, seed = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    struct.pack_into(">I", self_data, 0x2DC, stored)
    cpu.mem_write(SELF, bytes(self_data))
    player = bytearray(rng.getrandbits(8) for _ in range(0x8800))
    player[0x87AE] = player_byte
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
    query_target = branch_target(dol, QUERY_CALL)
    if query_target != 0x8004577C:
        raise AssertionError({"func_8004577C target mismatch": hex(query_target)})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_cde8_stored_flag")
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

    rng = random.Random(0xCDE8)
    cases = []
    for stored in (0, 1, 0xFFFFFFFF, 0x80000000):
        for player_byte in (0x63, 0x62, 0x64, 0, 1, rng.randrange(256)):
            for _ in range(40):
                cases.append((stored, player_byte, rng.getrandbits(32), rng.getrandbits(32),
                              rng.getrandbits(32)))
    values = [0, 1, 0xFFFFFFFF]
    histogram = {0: 0, 1: 0}
    for index, case in enumerate(cases):
        draws["values"] = [values[index % len(values)]]
        draws["index"] = 0
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach CE3C join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        used = draws["index"]
        histogram[used] += 1

        draws["index"] = 0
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
        if (actual_self != expected_self or out_r28 != expected_r28 or out_r29 != expected_r29
                or draws["index"] != used):
            raise AssertionError({"case": index, "input": case,
                "r28": [hex(expected_r28), hex(out_r28)], "r29": [hex(expected_r29), hex(out_r29)],
                "calls": [used, draws["index"]]})

    source = ROOT / "research/player_combat_zero_target_cde8_stored_flag.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_cde8_stored_flag.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "routes": ["0x8004ce3c"], "calls_compared": {NAME: len(cases)},
        "call_histogram": {str(k): v for k, v in histogram.items()},
        "scope": "Compares the full 0x400-byte instance and returned r28/r29 across the self+0x2DC stored-flag test, the player+0x87AE == 0x63 short-circuit, the func_8004577C(player+0x8770) query, the 0x2DC clear with r29 bit 0x00020000, and the nonzero-query r29 bit 0x00100000, through the CE3C join.",
        "dependencies": [{"name": "func_8004577C", "address": "0x8004577C",
            "treatment": "decoded from the DOL bl at 0x8004CE0C and intercepted at the call boundary; object pointer player+0x8770 asserted; deterministic return values"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_cde8_stored_flag.cpp": sha(source),
            "research/player_combat_zero_target_cde8_stored_flag.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_cde8_stored_flag.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_cde8_stored_flag.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL CDE8 stored-flag comparisons")


if __name__ == "__main__":
    main()
