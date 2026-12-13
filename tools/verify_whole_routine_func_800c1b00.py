"""Differentially verify the whole original routine func_800C1B00 (40-byte copy and a call) against the pristine DOL.

func_800CCE48 is intercepted at its call boundary, with its two arguments recorded in order. Its bl site (0x800C1BB8) is decoded from
the DOL and asserted. The source block at 0x81130100 and the destination at 0x81130300 are randomized, and the third argument is random.
The destination block (0x40 bytes), the source block (0x80 bytes) and the recorded call are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C1B00"
START = 0x800C1B00
CALLEE = 0x800CCE48
CALL_SITE = 0x800C1BB8
SOURCE, SOURCE_SIZE = 0x81130100, 0x80
DEST, DEST_SIZE = 0x81130300, 0x40
REPORT = ROOT / "build/research/whole-routine-func-800c1b00-verification.json"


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
    if branch_target(dol, CALL_SITE) != CALLEE:
        raise AssertionError({"call target": hex(CALL_SITE), "decoded": hex(branch_target(dol, CALL_SITE))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == CALLEE:
            state["events"].append(("call", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x800C1B00)
    cases = [(rng.getrandbits(32), rng.getrandbits(32)) for _ in range(96)]

    def run(machine, start, third, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        cpu.mem_write(SOURCE, bytes(local.getrandbits(8) for _ in range(SOURCE_SIZE)))
        cpu.mem_write(DEST, bytes(local.getrandbits(8) for _ in range(DEST_SIZE)))
        cpu.reg_write(UC_PPC_REG_3, SOURCE)
        cpu.reg_write(UC_PPC_REG_4, DEST)
        cpu.reg_write(UC_PPC_REG_5, third)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(DEST, DEST_SIZE)), bytes(cpu.mem_read(SOURCE, SOURCE_SIZE)))

    for index_case, (third, seed) in enumerate(cases):
        expected = run(original, START, third, seed)
        actual = run(candidate, candidate.symbols[NAME], third, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "third": hex(third), "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C1B00: 96 cases with random source, destination and third-argument words. func_800CCE48 is intercepted with its two arguments recorded in order; its bl site is decoded and asserted. The 0x40-byte destination, the 0x80-byte source and the recorded call are compared in full.",
        "dependencies": [
            {"name": "func_800CCE48", "address": hex(CALLEE), "treatment": "decoded from DOL bl at 0x800C1BB8; intercepted; two arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c1b00.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C1B00 whole-routine comparisons")


if __name__ == "__main__":
    main()
