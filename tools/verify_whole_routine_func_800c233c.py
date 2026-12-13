"""Differentially verify the whole original routine func_800C233C (table and state reset) against the pristine DOL.

The SDK memset runs from the DOL in both executions. The routine makes no other calls. Its table, block and global words
are randomized, the argument is random, and the whole region (0x80204A60..0x80204E00 plus the small-data globals 0x80259738,
0x80259788 and 0x80259DA8, read through r13 with base 0x802613A0) is compared in full after each run.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C233C"
START = 0x800C233C
MEMSET_CALL, MEMSET = 0x800C2390, 0x80082874
R13 = 0x802613A0
REGION, REGION_SIZE = 0x80204A60, 0x0400
GLOBALS = [0x80259738, 0x80259788, 0x80259DA8]
REPORT = ROOT / "build/research/whole-routine-func-800c233c-verification.json"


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
    if branch_target(dol, MEMSET_CALL) != MEMSET:
        raise AssertionError({"call target": hex(branch_target(dol, MEMSET_CALL))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0xC233C)
    cases = [(rng.getrandbits(32), rng.getrandbits(32)) for _ in range(96)]

    def run(machine, start, argument, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(REGION, bytes(local.getrandbits(8) for _ in range(REGION_SIZE)))
        for g in GLOBALS:
            cpu.mem_write(g, local.getrandbits(32).to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_3, argument)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (bytes(cpu.mem_read(REGION, REGION_SIZE)), tuple(bytes(cpu.mem_read(g, 4)) for g in GLOBALS))

    for index, (argument, seed) in enumerate(cases):
        expected = run(original, START, argument, seed)
        actual = run(candidate, candidate.symbols[NAME], argument, seed)
        if actual != expected:
            raise AssertionError({"case": index, "argument": hex(argument)})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C233C: 96 cases with random argument, random region and global contents. The SDK memset (0x80082874) runs from the DOL; the routine makes no other calls. The 0x400-byte region (0x80204A60 onward) and the three small-data globals (0x80259738, 0x80259788, 0x80259DA8) are compared in full.",
        "dependencies": [
            {"name": "memset", "address": hex(MEMSET), "treatment": "decoded from the DOL bl at 0x800C2390; executed from the DOL"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c233c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C233C whole-routine comparisons")


if __name__ == "__main__":
    main()
