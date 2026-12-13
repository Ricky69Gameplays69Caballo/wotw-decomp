"""Differentially verify the whole original routine func_8009E8C0 (CARD block slot allocation) against the pristine DOL.

func_8009EA74 (verified CARD routine) is intercepted at its tail-call site (0x8009E9BC, decoded and asserted); the interception records its
two arguments and returns a scripted value. The CARD block for channel 0 or 1 is at 0x801EF950 + channel * 0x110. Its first word is zero in
about a quarter of cases (the -3 path), its word +0x88 names a table at 0x81130000, its halfword +0x10 is the bound (0 to 12). The table has
halfword +6 (available count) and +8 (cursor), and a halfword array at +0 that is zero or nonzero per slot. The available count is random so the
-9 path occurs, and the array is random so visits both allocate and skip. The visit-count error (-6) occurs when the bound is small. The
return value, the CARD blocks, the table and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8009E8C0"
START = 0x8009E8C0
CALLEE = 0x8009EA74
CALL_SITE = 0x8009E9BC
BLOCKS = 0x801EF950
BLOCK_STRIDE, BLOCK_COUNT = 0x110, 2
TABLE = 0x81130000
TABLE_SIZE = 0x40
REPORT = ROOT / "build/research/whole-routine-func-8009e8c0-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def branch_target(dol, address):
    word = struct.unpack(">I", dol.read(address, 4))[0]
    if (word >> 26) != 18 or (word & 3) != 1:
        raise AssertionError(f"not a bl at {address:#x}")
    offset = word & 0x03FFFFFC
    if offset & 0x02000000:
        offset -= 0x04000000
    return (address + offset) & 0xFFFFFFFF


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, CALL_SITE) != CALLEE:
        raise AssertionError({"call target": hex(branch_target(dol, CALL_SITE))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "result": 0}

    def hook(cpu, address, size, data):
        if address == CALLEE:
            state["events"].append(("tail", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
            cpu.reg_write(UC_PPC_REG_3, state["result"] & 0xFFFFFFFF)
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8009E8C0)
    cases = []
    for _ in range(96):
        channel = rng.randrange(0, BLOCK_COUNT)
        block_first = 0 if rng.random() < 0.25 else rng.getrandbits(32) | 1
        bound = rng.choice([0, 3, 5, 6, 8, 12, rng.randrange(0, 13)])
        available = rng.choice([0, 1, 2, 3, 6, rng.randrange(0, 12)])
        cursor = rng.randrange(0, 13)
        request = rng.randrange(0, 5)
        array = [rng.choice([0, 0, 1, 0xFFFF, rng.randrange(0, 13)]) for _ in range(13)]
        result = rng.getrandbits(32)
        cases.append((channel, block_first, bound, available, cursor, request, array, result, rng.getrandbits(32)))

    def run(machine, start, channel, block_first, bound, available, cursor, request, array, result, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["result"] = result
        block_address = BLOCKS + channel * BLOCK_STRIDE
        block = bytearray(local.getrandbits(8) for _ in range(BLOCK_STRIDE))
        block[0:4] = block_first.to_bytes(4, "big")
        block[0x10:0x12] = bound.to_bytes(2, "big")
        block[0x88:0x8C] = TABLE.to_bytes(4, "big")
        cpu.mem_write(block_address, bytes(block))
        table = bytearray(local.getrandbits(8) for _ in range(TABLE_SIZE))
        table[6:8] = available.to_bytes(2, "big")
        table[8:10] = cursor.to_bytes(2, "big")
        for index, value in enumerate(array):
            table[2 * index:2 * index + 2] = value.to_bytes(2, "big")
        cpu.mem_write(TABLE, bytes(table))
        cpu.reg_write(UC_PPC_REG_3, channel)
        cpu.reg_write(UC_PPC_REG_4, request)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]),
            bytes(cpu.mem_read(BLOCKS, BLOCK_STRIDE * BLOCK_COUNT)), bytes(cpu.mem_read(TABLE, TABLE_SIZE)))

    outcomes = {}
    for index_case, (channel, block_first, bound, available, cursor, request, array, result, seed) in enumerate(cases):
        args = (channel, block_first, bound, available, cursor, request, array, result, seed)
        expected = run(original, START, *args)
        actual = run(candidate, candidate.symbols[NAME], *args)
        if actual != expected:
            names = ["ret", "events", "blocks", "table"]; diff = [names[i] for i in range(4) if expected[i] != actual[i]]; raise AssertionError({"case": index_case, "differs": diff, "args": [channel, block_first, bound, available, cursor, request], "expected_events": expected[1], "actual_events": actual[1], "expected_table": expected[3].hex(), "actual_table": actual[3].hex(), "expected_blocks": expected[2][:40].hex(), "actual_blocks": actual[2][:40].hex()})
        key = str(expected[0] if expected[0] < 0x80000000 else expected[0] - 0x100000000)
        outcomes[key] = outcomes.get(key, 0) + 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8009E8C0: 96 cases over channels 0 and 1 with a zero first word in about a quarter, bounds 0 to 12, available counts that exercise the -9 path, cursors 0 to 12, requests 0 to 4, and random halfword arrays. func_8009EA74 is intercepted at its tail-call site (decoded and asserted), its two arguments recorded and its return value scripted. The return value, both CARD blocks, the table and the recorded call are compared in full. Return values: " + json.dumps(outcomes) + ".",
        "dependencies": [
            {"name": "func_8009EA74", "address": hex(CALLEE), "treatment": "verified CARD routine; decoded from DOL tail-call bl at 0x8009E9BC; intercepted; two arguments compared; scripted return"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8009e8c0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8009E8C0 whole-routine comparisons; returns {outcomes}")


if __name__ == "__main__":
    main()
