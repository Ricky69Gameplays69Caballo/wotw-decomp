"""Differentially verify the whole original routine func_800B1B50 (byte-packing debug report) against the pristine DOL.

OSReport (0x8008A9B4) is intercepted; its arguments are recorded in order, and the packed word that the original passes by
pointer is read by contents at call time (its stack address is not compared). The argument structure, the record bytes and
the link word are randomized in a RAM region. The caller's r4 is random and must be passed through unchanged.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800B1B50"
START = 0x800B1B50
OSREPORT = 0x8008A9B4
CALL = 0x800B1BC8
ARG, RECORD, LINK = 0x81120000, 0x81121000, 0x81122000
REPORT = ROOT / "build/research/whole-routine-func-800b1b50-verification.json"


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
    if branch_target(dol, CALL) != OSREPORT:
        raise AssertionError({"call target": hex(branch_target(dol, CALL))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address != OSREPORT:
            return
        pointer = cpu.reg_read(UC_PPC_REG_5)
        packed = bytes(cpu.mem_read(pointer, 4))
        state["events"].append(("osreport", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
            packed, cpu.reg_read(UC_PPC_REG_6), cpu.reg_read(UC_PPC_REG_7)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xB1B50)
    cases = [rng.getrandbits(32) for _ in range(96)]

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        record = bytes(local.getrandbits(8) for _ in range(16))
        cpu.mem_write(RECORD, record)
        argument_block = bytearray(local.getrandbits(8) for _ in range(0x40))
        struct.pack_into(">I", argument_block, 0x0C, local.getrandbits(32))
        struct.pack_into(">I", argument_block, 0x10, LINK)
        struct.pack_into(">I", argument_block, 0x14, RECORD)
        cpu.mem_write(ARG, bytes(argument_block))
        cpu.mem_write(LINK + 0x24, local.getrandbits(32).to_bytes(4, "big"))
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_3, ARG)
        cpu.reg_write(UC_PPC_REG_4, local.getrandbits(32))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return list(state["events"])

    for index, seed in enumerate(cases):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B1B50: 96 cases with random record bytes (sign-extension cases included), random argument fields and a random caller r4 (passed through). OSReport (0x8008A9B4) is intercepted; its arguments are recorded in order, with the packed word read by contents at call time. The stack address of the packed word is not compared.",
        "dependencies": [
            {"name": "OSReport", "address": hex(OSREPORT), "treatment": "decoded from the DOL bl at 0x800B1BC8; intercepted; arguments and packed word contents compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b1b50.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B1B50 whole-routine comparisons")


if __name__ == "__main__":
    main()
