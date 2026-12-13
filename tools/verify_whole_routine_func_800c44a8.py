"""Differentially verify the whole original routine func_800C44A8 (table clear and child teardown) against the pristine DOL.

func_800CEC64, func_800CCB28 and func_800D00C8 are intercepted at their call boundaries; their arguments are recorded in order.
The bl sites are decoded from the DOL and asserted: 0x800C451C (func_800CEC64), 0x800C4528 (func_800CCB28) and 0x800C4534
(func_800D00C8). The table at 0x8020901C is randomized with 0 to 32 entries (count at 0x80259790, through r13). Table entries
are the object, other values, or zero. The object block (0x100 bytes at 0x81130100) gets random bytes with +0x88 equal to 2 in
some cases, and its +4 word is zero or a valid child pointer. The table, the count word, the object block and the recorded calls
are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C44A8"
START = 0x800C44A8
CEC64, CCB28, D00C8 = 0x800CEC64, 0x800CCB28, 0x800D00C8
CALLS = {0x800C451C: CEC64, 0x800C4528: CCB28, 0x800C4534: D00C8}
R13 = 0x802613A0
COUNT = 0x80259790
TABLE, TABLE_SLOTS = 0x8020901C, 32
OBJECT, OBJECT_SIZE = 0x81130100, 0x100
CHILD_BASE = 0x81130300
REPORT = ROOT / "build/research/whole-routine-func-800c44a8-verification.json"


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
        if address == CEC64:
            state["events"].append(("cec64", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == CCB28:
            state["events"].append(("ccb28", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == D00C8:
            state["events"].append(("d00c8", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x44A8)
    cases = []
    for _ in range(96):
        count = rng.randrange(0, TABLE_SLOTS + 1)
        table = [rng.choice([OBJECT, OBJECT, 0, OBJECT + 0x40, rng.getrandbits(32)]) for _ in range(count)]
        mode_two = rng.random() < 0.2
        child = CHILD_BASE if rng.random() < 0.6 else 0
        cases.append((count, table, mode_two, child, rng.getrandbits(32)))

    def run(machine, start, count, table, mode_two, child, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        cpu.mem_write(COUNT, count.to_bytes(4, "big"))
        slots = bytearray(TABLE_SLOTS * 4)
        for index, value in enumerate(table):
            slots[index * 4:index * 4 + 4] = value.to_bytes(4, "big")
        cpu.mem_write(TABLE, bytes(slots))
        block = bytearray(local.getrandbits(8) for _ in range(OBJECT_SIZE))
        block[0x88:0x8C] = (2 if mode_two else local.getrandbits(8) | 3).to_bytes(4, "big")
        block[4:8] = child.to_bytes(4, "big")
        cpu.mem_write(OBJECT, bytes(block))
        if child:
            cpu.mem_write(CHILD_BASE, bytes(local.getrandbits(8) for _ in range(0x40)))
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(TABLE, TABLE_SLOTS * 4)),
            bytes(cpu.mem_read(COUNT, 4)), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)))

    branches = {"mode_two": 0, "child": 0}
    for index_case, (count, table, mode_two, child, seed) in enumerate(cases):
        expected = run(original, START, count, table, mode_two, child, seed)
        actual = run(candidate, candidate.symbols[NAME], count, table, mode_two, child, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "count": count, "expected": expected[0], "actual": actual[0]})
        if mode_two:
            branches["mode_two"] += 1
        elif child:
            branches["child"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C44A8: 96 cases with 0 to 32 table entries (object, other values or zero), the object's +0x88 word equal to 2 in some cases, and a child pointer present or absent. func_800CEC64, func_800CCB28 and func_800D00C8 are intercepted with ordered arguments compared. The table, the count word, the object block and the recorded calls are compared in full. Branch counts: " + json.dumps(branches) + ".",
        "dependencies": [
            {"name": "func_800CEC64", "address": hex(CEC64), "treatment": "decoded from DOL bl at 0x800C451C; intercepted; two arguments compared"},
            {"name": "func_800CCB28", "address": hex(CCB28), "treatment": "decoded from DOL bl at 0x800C4528; intercepted; two arguments compared"},
            {"name": "func_800D00C8", "address": hex(D00C8), "treatment": "decoded from DOL bl at 0x800C4534; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c44a8.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C44A8 whole-routine comparisons; branches {branches}")


if __name__ == "__main__":
    main()
