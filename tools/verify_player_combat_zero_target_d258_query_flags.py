"""Differentially verify the func_8004AFAC D258 bit-14 / 0x13C query block through the D320 join."""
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

NAME = "Func8004AFACD258QueryFlags"
START, JOIN = 0x8004D258, 0x8004D320
QUERY_CALL, CARRIED_CALL = 0x8004D2B0, 0x8004D2DC
SELF, PLAYER = 0x81330000, 0x81430000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
REPORT = ROOT / "build/research/player-combat-zero-target-d258-query-flags-verification.json"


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
    countdown, flag_13c, r28, r29, seed = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    struct.pack_into(">h", self_data, 0x13A, countdown)
    struct.pack_into(">I", self_data, 0x13C, flag_13c)
    cpu.mem_write(SELF, bytes(self_data))
    player = bytearray(rng.getrandbits(8) for _ in range(0x8800))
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
    carried_target = branch_target(dol, CARRIED_CALL)
    if query_target != 0x8004577C or carried_target != 0x800457A4:
        raise AssertionError({"call targets": [hex(query_target), hex(carried_target)]})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_d258_query_flags")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    draws = {"query": [], "qi": 0, "carried": [], "ci": 0}

    def hook_calls(cpu, address, size, data):
        if address in (query_target, carried_target):
            if cpu.reg_read(UC_PPC_REG_0 + 3) != PLAYER + 0x8770:
                raise AssertionError("unexpected player object pointer")
            if address == query_target:
                if draws["qi"] >= len(draws["query"]):
                    raise AssertionError("unexpected func_8004577C call")
                value = draws["query"][draws["qi"]]
                draws["qi"] += 1
            else:
                if draws["ci"] >= len(draws["carried"]):
                    raise AssertionError("unexpected IsCarriedObjWeapon call")
                value = draws["carried"][draws["ci"]]
                draws["ci"] += 1
            cpu.reg_write(UC_PPC_REG_0 + 3, value & 0xFFFFFFFF)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_calls)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    rng = random.Random(0xD258)
    countdowns = [0, 1, -1, 2, 0x7FFF, -0x8000]
    flags_13c = [0, 1, 0xFFFFFFFF, 0x80000000]
    cases = []
    for c in countdowns:
        for f in flags_13c:
            for _ in range(16):
                r29 = rng.getrandbits(32)
                cases.append((c, f, rng.getrandbits(32), r29 | (0x4000 if _ % 2 else 0) & 0xFFFFFFFF,
                              rng.getrandbits(32)))
    for _ in range(4000):
        cases.append((rng.choice(countdowns + [rng.randrange(-32768, 32768)]),
                      rng.choice(flags_13c + [rng.getrandbits(32)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))
    # Targeted batch: bit 14 clear and nonzero 0x13C, so both calls are reached.
    for _ in range(3000):
        cases.append((rng.choice(countdowns), rng.choice((1, 0xFFFFFFFF)),
                      rng.getrandbits(32), rng.getrandbits(32) & ~0x4000 & 0xFFFFFFFF,
                      rng.getrandbits(32)))

    results = [(0, 0), (0, 1), (1, 0), (1, 1), (0, 0), (0, 1)]
    histogram = {"query": {0: 0, 1: 0}, "carried": {0: 0, 1: 0}}
    for index, case in enumerate(cases):
        query_value, carried_value = results[index % len(results)]
        draws["query"] = [query_value]
        draws["carried"] = [carried_value]
        draws["qi"] = 0
        draws["ci"] = 0
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach D320 join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        used_q, used_c = draws["qi"], draws["ci"]
        histogram["query"][used_q] += 1
        histogram["carried"][used_c] += 1

        draws["qi"] = 0
        draws["ci"] = 0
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
                or (draws["qi"], draws["ci"]) != (used_q, used_c)):
            raise AssertionError({"case": index, "input": case,
                "diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:12],
                "r28": [hex(expected_r28), hex(out_r28)], "r29": [hex(expected_r29), hex(out_r29)],
                "calls": [[used_q, used_c], [draws["qi"], draws["ci"]]]})

    source = ROOT / "research/player_combat_zero_target_d258_query_flags.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_d258_query_flags.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "call_histograms": histogram,
        "routes": ["0x8004d320"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance and returned r28/r29 across the r29 bit-14 gate, the signed self+0x13A test that stores 1 to self+0x13C, the nonzero self+0x13C branch with func_8004577C and IsCarriedObjWeapon queries at player+0x8770, the r29 bits 0x00100000 / 0x20 / 0x80 / 0x40 results, and the 0x13C clear, through the D320 join.",
        "dependencies": [
            {"name": "func_8004577C", "address": "0x8004577C",
             "treatment": "decoded from the DOL bl at 0x8004D2B0 and intercepted at the call boundary; object pointer player+0x8770 asserted; deterministic return values"},
            {"name": "IsCarriedObjWeapon__13CPlayerObject", "address": "0x800457A4",
             "treatment": "decoded from the DOL bl at 0x8004D2DC and intercepted at the call boundary; object pointer player+0x8770 asserted; deterministic return values"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_d258_query_flags.cpp": sha(source),
            "research/player_combat_zero_target_d258_query_flags.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_d258_query_flags.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_d258_query_flags.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL D258 query-flag comparisons")


if __name__ == "__main__":
    main()
