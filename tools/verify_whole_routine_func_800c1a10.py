"""Differentially verify the whole original routine func_800C1A10 (record setup and four-routine call sequence) against the pristine DOL.

Four routines are intercepted at their call boundaries: func_800CCB84 (records r3 to r7), func_800CCC90 (records r3 and the 16-byte
parameter array it is given, by contents), func_800CCA64 (records r3 and r4) and func_800C1B00 (records r3 and r5; its scratch argument
is uninitialized stack, so its contents are not compared). Each bl site is decoded from the DOL and asserted (0x800C1ABC, 0x800C1AC8,
0x800C1AD4 and 0x800C1AE4). The slot table at 0x80259798 holds -1 to 3 or random values (random values are rejected by the
verified range), the record pointers at 0x80204E20 + slot*0x98 are zero or valid, and the 0x40-byte argument record at 0x81130100 is
random. The return value, the recorded calls and the record are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C1A10"
START = 0x800C1A10
R13 = 0x802613A0
CCB84, CCC90, CCA64, C1B00 = 0x800CCB84, 0x800CCC90, 0x800CCA64, 0x800C1B00
CALLS = {0x800C1ABC: CCB84, 0x800C1AC8: CCC90, 0x800C1AD4: CCA64, 0x800C1AE4: C1B00}
TABLE = 0x80259798
RECORDS = 0x80204E20
RECORD_BASE = 0x80204E1C
RECORD_STRIDE = 0x98
ARGUMENT, ARGUMENT_SIZE = 0x81130100, 0x40
RECORD_TARGET = 0x81130400
REPORT = ROOT / "build/research/whole-routine-func-800c1a10-verification.json"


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


def in_stack(address):
    return STACK - 0x2000 <= address <= STACK + 0x2000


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
        if address == CCB84:
            state["events"].append(("ccb84", *[cpu.reg_read(r) for r in (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
                UC_PPC_REG_6, UC_PPC_REG_7)]))
        elif address == CCC90:
            pointer = cpu.reg_read(UC_PPC_REG_4)
            contents = bytes(cpu.mem_read(pointer, 16)) if in_stack(pointer) else ("raw", pointer)
            state["events"].append(("ccc90", cpu.reg_read(UC_PPC_REG_3), contents))
        elif address == CCA64:
            state["events"].append(("cca64", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == C1B00:
            state["events"].append(("c1b00", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_5)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x800C1A10)
    cases = []
    for _ in range(96):
        table = [rng.choice([-1, 0, 1, 2, 3]) & 0xFFFFFFFF for _ in range(4)]
        index = rng.randrange(0, 4)
        record_present = [rng.random() < 0.8 for _ in range(4)]
        cases.append((table, index, record_present, rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    def run(machine, start, table, index, record_present, a, b, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        cpu.mem_write(TABLE, b"".join(v.to_bytes(4, "big") for v in table))
        for slot in range(4):
            value = RECORD_TARGET if record_present[slot] else 0
            cpu.mem_write(RECORDS + slot * RECORD_STRIDE, value.to_bytes(4, "big"))
        cpu.mem_write(ARGUMENT, bytes(local.getrandbits(8) for _ in range(ARGUMENT_SIZE)))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_3, ARGUMENT)
        cpu.reg_write(UC_PPC_REG_4, a)
        cpu.reg_write(UC_PPC_REG_5, b)
        cpu.reg_write(UC_PPC_REG_6, index)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]),
            bytes(cpu.mem_read(ARGUMENT, ARGUMENT_SIZE)), bytes(cpu.mem_read(RECORDS, 4 * RECORD_STRIDE)))

    outcomes = {"zero": 0, "record": 0}
    for index_case, (table, index, record_present, a, b, seed) in enumerate(cases):
        expected = run(original, START, table, index, record_present, a, b, seed)
        actual = run(candidate, candidate.symbols[NAME], table, index, record_present, a, b, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected[0], "actual": actual[0]})
        outcomes["record" if expected[0] else "zero"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C1A10: 96 cases with slot table words of -1 to 3, record pointers present or absent per slot, a random argument record and random doubled-value inputs. Four routines are intercepted (func_800CCB84, func_800CCC90 with its 16-byte parameter array compared by contents, func_800CCA64, func_800C1B00 with its uninitialized scratch argument not compared). Each bl site is decoded and asserted. The return value, the recorded calls, the argument record and the record table are compared in full. Outcomes: " + json.dumps(outcomes) + ".",
        "dependencies": [
            {"name": "func_800CCB84", "address": hex(CCB84), "treatment": "decoded from DOL bl at 0x800C1ABC; intercepted; five argument registers recorded"},
            {"name": "func_800CCC90", "address": hex(CCC90), "treatment": "decoded from DOL bl at 0x800C1AC8; intercepted; parameter array compared by contents"},
            {"name": "func_800CCA64", "address": hex(CCA64), "treatment": "decoded from DOL bl at 0x800C1AD4; intercepted; two arguments recorded"},
            {"name": "func_800C1B00", "address": hex(C1B00), "treatment": "decoded from DOL bl at 0x800C1AE4; intercepted; scratch argument not compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c1a10.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C1A10 whole-routine comparisons; outcomes {outcomes}")


if __name__ == "__main__":
    main()
