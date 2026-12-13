"""Differentially verify the whole original routine func_800BF25C (counter-indexed slot allocator) against the pristine DOL.

The counter at 0x80259700 is read through r13, which the verifier sets to the small-data base that resolves that
address. func_800BF4C4 is intercepted at its call boundary (one argument, recorded). The return value, the counter
and the event sequence are compared for every counter value from 0 to 16 plus random values.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BF25C"
START = 0x800BF25C
CALL, CALLEE = 0x800BF2A0, 0x800BF4C4
COUNTER = 0x80259700
R13 = 0x802613A0   # lwz r0, 0x8360(r13) reads 0x80259700 (0x8360 is -0x7CA0)
REPORT = ROOT / "build/research/whole-routine-func-800bf25c-verification.json"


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
    if branch_target(dol, CALL) != CALLEE:
        raise AssertionError({"call target": hex(branch_target(dol, CALL))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address != CALLEE:
            return
        state["events"].append(("slot_fail", cpu.reg_read(UC_PPC_REG_3)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    cases = list(range(0, 17)) + [random.Random(0xBF25C).getrandbits(32) for _ in range(48)]

    def run(machine, start, counter):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(COUNTER, struct.pack(">I", counter & 0xFFFFFFFF))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                bytes(cpu.mem_read(COUNTER, 4)))

    for counter in cases:
        expected = run(original, START, counter)
        actual = run(candidate, candidate.symbols[NAME], counter)
        if actual != expected:
            raise AssertionError({"counter": hex(counter), "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BF25C: counter values 0 to 16 and random words. The counter at 0x80259700 is read through r13 set to the small-data base for that address. func_800BF4C4 is intercepted at 0x800BF4C4 with its one argument (0x800F8A48) compared. The return value, the event sequence and the counter word are compared.",
        "dependencies": [
            {"name": "func_800BF4C4", "address": hex(CALLEE), "treatment": "decoded from the DOL bl at 0x800BF2A0; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bf25c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BF25C whole-routine comparisons")


if __name__ == "__main__":
    main()
