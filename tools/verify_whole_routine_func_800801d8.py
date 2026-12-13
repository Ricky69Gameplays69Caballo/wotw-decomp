"""Differentially verify the whole original routine func_800801D8 (aligned guarded setup) against the pristine DOL.

func_80080620 and func_80080064 are intercepted at their call boundaries (both are verified routines, so the interceptions
stand in for them). Their bl sites are decoded from the DOL and asserted (0x80080210 and 0x80080234). The six arguments are
random; argument2 and argument3 are 32-byte aligned in about half the cases. The recorded calls, the return value and the
globals at 0x801ED380 through 0x801ED3A0 and 0x80183CF0 through 0x80183CF8 are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_8, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800801D8"
START = 0x800801D8
FLUSH, SETUP = 0x80080620, 0x80080064
CALLS = {0x80080210: FLUSH, 0x80080234: SETUP}
GLOBALS_A, GLOBALS_A_SIZE = 0x801ED380, 0x20
GLOBALS_B, GLOBALS_B_SIZE = 0x80183CF0, 0x08
GLOBAL_D, GLOBAL_F = 0x80183CF4, 0x801ED394
REPORT = ROOT / "build/research/whole-routine-func-800801d8-verification.json"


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
        if address == FLUSH:
            state["events"].append(("flush",))
        elif address == SETUP:
            state["events"].append(("setup", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                cpu.reg_read(UC_PPC_REG_5), cpu.reg_read(UC_PPC_REG_6)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x801D8)
    cases = []
    for _ in range(96):
        values = [rng.getrandbits(32) for _ in range(6)]
        if rng.random() < 0.5:
            values[1] &= ~0x1F
            values[2] &= ~0x1F
        else:
            values[rng.choice([1, 2])] |= rng.randrange(1, 32)
        cases.append((values, rng.getrandbits(32)))

    def run(machine, start, values, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        cpu.mem_write(GLOBALS_A, bytes(local.getrandbits(8) for _ in range(GLOBALS_A_SIZE)))
        cpu.mem_write(GLOBALS_B, bytes(local.getrandbits(8) for _ in range(GLOBALS_B_SIZE)))
        cpu.mem_write(GLOBAL_F, bytes(local.getrandbits(8) for _ in range(4)))
        cpu.mem_write(GLOBAL_D, bytes(local.getrandbits(8) for _ in range(4)))
        for register, value in zip((UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6,
                UC_PPC_REG_7, UC_PPC_REG_8), values):
            cpu.reg_write(register, value)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]),
            bytes(cpu.mem_read(GLOBALS_A, GLOBALS_A_SIZE)), bytes(cpu.mem_read(GLOBALS_B, GLOBALS_B_SIZE)),
            bytes(cpu.mem_read(GLOBAL_F, 4)), bytes(cpu.mem_read(GLOBAL_D, 4)))

    returns = {}
    for index_case, (values, seed) in enumerate(cases):
        expected = run(original, START, values, seed)
        actual = run(candidate, candidate.symbols[NAME], values, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "values": [hex(v) for v in values],
                "expected": expected[0], "actual": actual[0]})
        returns[expected[0]] = returns.get(expected[0], 0) + 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800801D8: 96 cases with six random arguments, argument2 and argument3 aligned to 32 bytes in about half the cases. func_80080620 and func_80080064 are intercepted (both verified routines) with their arguments compared. The return value, the recorded calls and the globals at 0x801ED380-0x801ED3A0 and 0x80183CF0-0x80183CF8 are compared in full.",
        "dependencies": [
            {"name": "func_80080620", "address": hex(FLUSH), "treatment": "decoded from DOL bl at 0x80080210; intercepted"},
            {"name": "func_80080064", "address": hex(SETUP), "treatment": "decoded from DOL bl at 0x80080234; intercepted; four arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800801d8.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800801D8 whole-routine comparisons; returns {dict(sorted(returns.items()))}")


if __name__ == "__main__":
    main()
