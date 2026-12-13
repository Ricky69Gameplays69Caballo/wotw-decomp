"""Differentially verify the whole original routine func_800BBDEC (entry clear or SDK-callee pair) against the pristine DOL.

func_800E4F50 is intercepted at its call boundary and its arguments are recorded in order. The two call sites are decoded from
the DOL and asserted (0x800BBE6C for both calls, which share the bl site in the loop, so the decoded targets are checked there).
Each case randomizes argument1 (zero or nonzero), argument2 (exactly 0xFFFF in half the cases), and the 0x80-byte block at
0x801F9238 that the routine reads and writes. The recorded calls and the whole block are compared after each run.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BBDEC"
START = 0x800BBDEC
CALLEE = 0x800E4F50
CALL_SITES = [0x800BBE6C]
BLOCK, BLOCK_SIZE = 0x801F9238, 0x80
REPORT = ROOT / "build/research/whole-routine-func-800bbdec-verification.json"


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
    for site in CALL_SITES:
        if branch_target(dol, site) != CALLEE:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address != CALLEE:
            return
        state["events"].append(("call", cpu.reg_read(UC_PPC_REG_3)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xBBDEC)
    cases = []
    for _ in range(96):
        argument1 = 0 if rng.random() < 0.5 else rng.getrandbits(32) | 1
        if rng.random() < 0.5:
            argument2 = 0x0000FFFF
        else:
            argument2 = rng.choice([0x1FFFF, 0xFFFE, 0x0000FFFF | (rng.getrandbits(16) << 16), rng.getrandbits(32)])
        cases.append((argument1, argument2, rng.getrandbits(32)))

    def run(machine, start, argument1, argument2, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        cpu.mem_write(BLOCK, bytes(local.getrandbits(8) for _ in range(BLOCK_SIZE)))
        cpu.reg_write(UC_PPC_REG_3, argument1)
        cpu.reg_write(UC_PPC_REG_4, argument2)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(BLOCK, BLOCK_SIZE)))

    for index_case, (argument1, argument2, seed) in enumerate(cases):
        expected = run(original, START, argument1, argument2, seed)
        actual = run(candidate, candidate.symbols[NAME], argument1, argument2, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "argument1": argument1, "argument2": hex(argument2),
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BBDEC: 96 cases with argument1 zero or nonzero, argument2 exactly 0xFFFF or near values, and a random 0x80-byte block at 0x801F9238. func_800E4F50 is intercepted with ordered arguments compared. The recorded calls and the whole block are compared in full.",
        "dependencies": [
            {"name": "func_800E4F50", "address": hex(CALLEE), "treatment": "SDK_MIDDLEWARE; decoded from DOL bl at 0x800BBE6C; intercepted; arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bbdec.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BBDEC whole-routine comparisons")


if __name__ == "__main__":
    main()
