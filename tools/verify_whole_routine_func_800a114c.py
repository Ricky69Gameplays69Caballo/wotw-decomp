"""Differentially verify the whole original routine func_800A114C (record match with flag-gated comparisons) against the pristine DOL.

func_800A0F84 (verified; its return value is scripted from -4, -10 and 0) and func_800C91D4 (verified byte compare; intercepted and computed
in Python from the same memory) are intercepted at their call boundaries. The five bl sites are decoded from the DOL and asserted: 0x800A1164
(func_800A0F84) and 0x800A11A0, 0x800A11B8, 0x800A11E4, 0x800A11FC (func_800C91D4). The context block at 0x81130100 holds a pointer at +0x10C to a
random block at 0x81130400; the record at 0x81130300 has random bytes with +0x34 random; the table at 0x801EFB70 and the mask byte at 0x80259632
are random. The return value, the record, the context and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800A114C"
START = 0x800A114C
R13 = 0x802613A0
SELECT, COMPARE = 0x800A0F84, 0x800C91D4
CALLS = {0x800A1164: SELECT, 0x800A11A0: COMPARE, 0x800A11B8: COMPARE, 0x800A11E4: COMPARE, 0x800A11FC: COMPARE}
CONTEXT = 0x81130100
RECORD = 0x81130300
SAVED = 0x81130400
TABLE = 0x801EFB70
MASK = 0x80259632
REPORT = ROOT / "build/research/whole-routine-func-800a114c-verification.json"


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
    state = {"events": [], "select": 0}

    def compare(cpu, left, right, count):
        for i in range(count):
            a = cpu.mem_read(left + i, 1)[0]
            b = cpu.mem_read(right + i, 1)[0]
            if a != b:
                return (a - b) & 0xFFFFFFFF
        return 0

    def hook(cpu, address, size, data):
        if address == SELECT:
            state["events"].append(("select", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
            cpu.reg_write(UC_PPC_REG_3, state["select"] & 0xFFFFFFFF)
        elif address == COMPARE:
            left, right, count = cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4), cpu.reg_read(UC_PPC_REG_5)
            state["events"].append(("compare", left, right, count))
            cpu.reg_write(UC_PPC_REG_3, compare(cpu, left, right, count))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xA114C)
    cases = []
    for _ in range(96):
        select = rng.choice([-4, -10, -10, 0]) & 0xFFFFFFFF
        flag = rng.choice([0x00, 0x20, 0x40, 0x60, 0x04, 0x24, 0x44, 0x64, 0x34, rng.getrandbits(8)])
        mask = rng.choice([0xFF, 0xFF, 0x60, rng.getrandbits(8)])
        table_match = rng.random() < 0.5
        cases.append((select, flag, mask, table_match, rng.getrandbits(32)))

    def run(machine, start, select, flag, mask, table_match, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["select"] = select
        cpu.mem_write(CONTEXT, bytes(local.getrandbits(8) for _ in range(0x110)))
        cpu.mem_write(CONTEXT + 0x10C, SAVED.to_bytes(4, "big"))
        cpu.mem_write(SAVED, bytes(local.getrandbits(8) for _ in range(0x10)))
        cpu.mem_write(TABLE, bytes(local.getrandbits(8) for _ in range(8)))
        record = bytearray(local.getrandbits(8) for _ in range(0x40))
        record[0x34] = flag
        if table_match:
            record[0:4] = bytes(cpu.mem_read(TABLE, 4))
            record[4:6] = bytes(cpu.mem_read(TABLE + 4, 2))
        cpu.mem_write(RECORD, bytes(record))
        cpu.mem_write(MASK, bytes([mask]))
        cpu.reg_write(UC_PPC_REG_3, CONTEXT)
        cpu.reg_write(UC_PPC_REG_4, RECORD)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]),
            bytes(cpu.mem_read(RECORD, 0x40)), bytes(cpu.mem_read(CONTEXT, 0x110)))

    results = {}
    for index_case, (select, flag, mask, table_match, seed) in enumerate(cases):
        args = (select, flag, mask, table_match, seed)
        expected = run(original, START, *args)
        actual = run(candidate, candidate.symbols[NAME], *args)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected[0], "actual": actual[0]})
        key = str(expected[0] if expected[0] < 0x80000000 else expected[0] - 0x100000000)
        results[key] = results.get(key, 0) + 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800A114C: 96 cases with func_800A0F84 scripted to return -4, -10 or 0, flag bytes covering bits 0x20, 0x40 and 0x4, a mask byte, and the record's first six bytes matching the table in about half the cases. func_800A0F84 and func_800C91D4 are intercepted (the byte compare computed in Python from the same memory); all five bl sites are decoded and asserted. The return value, the record, the context and the recorded calls are compared in full. Return values: " + json.dumps(results) + ".",
        "dependencies": [
            {"name": "func_800A0F84", "address": hex(SELECT), "treatment": "verified; decoded from DOL bl at 0x800A1164; intercepted; scripted return"},
            {"name": "func_800C91D4", "address": hex(COMPARE), "treatment": "verified; decoded from DOL bl at 0x800A11A0, 0x800A11B8, 0x800A11E4 and 0x800A11FC; intercepted; byte compare computed from memory"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800a114c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800A114C whole-routine comparisons; returns {results}")


if __name__ == "__main__":
    main()
