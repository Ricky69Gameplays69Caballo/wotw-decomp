"""Differentially verify the whole original routine func_800B23F8 (bump allocator) against the pristine DOL.

The error reporter func_800B9E08 is intercepted at its call boundary; its code argument is compared. The allocator
globals (0x80188664..0x80188670) and the output halfword are compared in full after each run.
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

NAME = "func_800B23F8"
START = 0x800B23F8
ERROR_CALL = 0x800B2450
ERROR = 0x800B9E08
GLOBALS = 0x80188664
GLOBALS_SIZE = 0x10
OUT = 0x81002000
REPORT = ROOT / "build/research/whole-routine-func-800b23f8-verification.json"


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
    if branch_target(dol, ERROR_CALL) != ERROR:
        raise AssertionError({"call target": hex(branch_target(dol, ERROR_CALL))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address != ERROR:
            return
        state["events"].append(("error", cpu.reg_read(UC_PPC_REG_3)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xB23F8)
    sizes = [0, 1, 31, 32, 33, 0x1F, 0xFFFFFFE0, 0xFFFFFFFF, 0x80000000, 0x7FFFFFFF] + [rng.getrandbits(20) for _ in range(40)]
    bases = [0x81000000, 0x81000020, 0x80FFFFE0, 0x81003FFF]
    cases = []
    for size in sizes:
        for base in bases:
            limit = rng.choice([base, base + 0x20, base + 0x1F, base + 0x40, base + 0x1000, 0xFFFFFFFF, 0])
            counter = rng.choice([0, 1, 0x7FFF, 0xFFFF, rng.getrandbits(16)])
            cases.append((size, base, limit, counter))
    cases += [(rng.getrandbits(32), rng.getrandbits(32) & 0xFFFFFFE0, rng.getrandbits(32), rng.getrandbits(16)) for _ in range(256)]

    def run(machine, start, size, base, limit, counter):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(0x80188664, struct.pack(">I", limit & 0xFFFFFFFF))
        cpu.mem_write(0x80188668, struct.pack(">I", base & 0xFFFFFFFF))
        cpu.mem_write(0x8018866C, struct.pack(">H", counter & 0xFFFF))
        cpu.mem_write(OUT, b"\xAA\xAA")
        cpu.reg_write(UC_PPC_REG_3, size & 0xFFFFFFFF)
        cpu.reg_write(UC_PPC_REG_4, OUT)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                bytes(cpu.mem_read(GLOBALS, GLOBALS_SIZE)), bytes(cpu.mem_read(OUT, 2)))

    for case in cases:
        expected = run(original, START, *case)
        actual = run(candidate, candidate.symbols[NAME], *case)
        if actual != expected:
            raise AssertionError({"case": case, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B23F8: the 32-byte rounded bump allocation is compared over sizes including wraparound, pointer and limit boundaries, and the overflow path. The error reporter func_800B9E08 is intercepted and its code argument (0x11) compared. The return value, the 16-byte allocator global block (0x80188664..0x80188674), and the output halfword are compared in full.",
        "dependencies": [
            {"name": "func_800B9E08", "address": hex(ERROR), "treatment": "decoded from the DOL bl at 0x800B2450; intercepted; code argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b23f8.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B23F8 whole-routine comparisons")


if __name__ == "__main__":
    main()
