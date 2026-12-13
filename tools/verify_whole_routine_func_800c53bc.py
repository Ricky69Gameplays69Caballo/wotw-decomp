"""Differentially verify the whole original routine func_800C53BC (table entry flag gate and first-record match) against the pristine DOL.

func_800C4E58, func_800C4CF0 and func_800C6C00 are intercepted at their call boundaries; the arguments are recorded in order. The
bl sites are decoded from the DOL and asserted: 0x800C5444 (func_800C4E58), 0x800C544C (func_800C4CF0) and 0x800C5468 (func_800C6C00).
The routine reads the 0x64-byte table at 0x8020741C (flag at +0x5C) and the 0xF0-byte record array at 0x8020921C. The scan counter
exits after the first record, so only that record's words are randomized to match or miss the entry address. The table, the record
array and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C53BC"
START = 0x800C53BC
CALLEE_A, CALLEE_B, CALLEE_C = 0x800C4E58, 0x800C4CF0, 0x800C6C00
CALLS = {0x800C5444: CALLEE_A, 0x800C544C: CALLEE_B, 0x800C5468: CALLEE_C}
R13 = 0x802613A0
TABLE, TABLE_SIZE = 0x8020741C, 0x600
RECORDS, RECORDS_SIZE = 0x8020921C, 0xF0 * 2
REPORT = ROOT / "build/research/whole-routine-func-800c53bc-verification.json"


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
    for site, target in CALLS.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address in (CALLEE_A, CALLEE_B, CALLEE_C):
            names = {CALLEE_A: "a", CALLEE_B: "b", CALLEE_C: "c"}
            state["events"].append((names[address], cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x53BC)
    cases = []
    for _ in range(96):
        index = rng.randrange(0, 6)
        flag = 0 if rng.random() < 0.3 else rng.getrandbits(32) | 1
        record_match = rng.random() < 0.5
        record_active = rng.random() < 0.6
        cases.append((index, flag, record_match, record_active, rng.getrandbits(32)))

    def run(machine, start, index, flag, record_match, record_active, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        table = bytearray(local.getrandbits(8) for _ in range(TABLE_SIZE))
        entry_offset = index * 0x64
        table[entry_offset + 0x5C:entry_offset + 0x60] = flag.to_bytes(4, "big")
        cpu.mem_write(TABLE, bytes(table))
        records = bytearray(local.getrandbits(8) for _ in range(RECORDS_SIZE))
        entry_address = TABLE + entry_offset
        records[0:4] = (entry_address if record_match else local.getrandbits(32)).to_bytes(4, "big")
        records[4:8] = ((local.getrandbits(32) | 1) if record_active else 0).to_bytes(4, "big")
        cpu.mem_write(RECORDS, bytes(records))
        cpu.reg_write(UC_PPC_REG_3, index)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(TABLE, TABLE_SIZE)),
            bytes(cpu.mem_read(RECORDS, RECORDS_SIZE)))

    branches = {"flag_zero": 0, "matched": 0, "missed": 0}
    for index_case, (index, flag, record_match, record_active, seed) in enumerate(cases):
        expected = run(original, START, index, flag, record_match, record_active, seed)
        actual = run(candidate, candidate.symbols[NAME], index, flag, record_match, record_active, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "index": index, "expected": expected[0], "actual": actual[0]})
        if flag == 0:
            branches["flag_zero"] += 1
        elif record_match and record_active:
            branches["matched"] += 1
        else:
            branches["missed"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C53BC: 96 cases over table indices 0 to 5 with the flag zero (about 30%) or nonzero, the first record matching or not, and active or inactive. func_800C4E58, func_800C4CF0 and func_800C6C00 are intercepted with ordered arguments compared; their bl sites are decoded and asserted. The table, the record array and the recorded calls are compared in full. Branch counts: " + json.dumps(branches) + ".",
        "dependencies": [
            {"name": "func_800C4E58", "address": hex(CALLEE_A), "treatment": "decoded from DOL bl at 0x800C5444; intercepted; argument compared"},
            {"name": "func_800C4CF0", "address": hex(CALLEE_B), "treatment": "decoded from DOL bl at 0x800C544C; intercepted; argument compared"},
            {"name": "func_800C6C00", "address": hex(CALLEE_C), "treatment": "decoded from DOL bl at 0x800C5468; intercepted; record address compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c53bc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C53BC whole-routine comparisons; branches {branches}")


if __name__ == "__main__":
    main()
