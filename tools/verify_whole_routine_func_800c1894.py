"""Differentially verify the whole original routine func_800C1894 (DVD open with diagnostic and flag branches) against the
pristine DOL.

DVDOpen is intercepted with a scripted status (0, 1, or -1); func_800C03A8 is intercepted with its arguments recorded.
The file record flag at 0x8020499C+0x34 and the word at 0x80204970 are randomized and compared, with the events and the
return value.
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

NAME = "func_800C1894"
START = 0x800C1894
CALLS = {0x800C18B0: 0x80092D90, 0x800C18CC: 0x800C03A8, 0x800C18F8: None, 0x800C1900: 0x800C03A8}
DVD_OPEN, HELPER = 0x80092D90, 0x800C03A8
RECORD = 0x8020499C
FLAG_OUT, FLAG_IN = RECORD - 0x2C, RECORD + 0x34
REPORT = ROOT / "build/research/whole-routine-func-800c1894-verification.json"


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
        if target is None:
            continue
        if branch_target(dol, site) != target:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "status": 0}

    def hook(cpu, address, size, data):
        if address == DVD_OPEN:
            state["events"].append(("dvdopen", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["status"] & 0xFFFFFFFF)
        elif address == HELPER:
            state["events"].append(("helper", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xC1894)
    cases = []
    for _ in range(96):
        argument = rng.choice([0, 0x81000000, rng.getrandbits(32)])
        status = rng.choice([0, 1, 0xFFFFFFFF, rng.getrandbits(32)])
        flag_in = rng.choice([0, 0, 1, rng.getrandbits(32)])
        flag_out = rng.getrandbits(32)
        cases.append((argument, status, flag_in, flag_out))

    def run(machine, start, argument, status, flag_in, flag_out):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(FLAG_IN, struct.pack(">I", flag_in))
        cpu.mem_write(FLAG_OUT, struct.pack(">I", flag_out))
        state["status"] = status
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_3, argument)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]),
                bytes(cpu.mem_read(FLAG_OUT, 4)), bytes(cpu.mem_read(FLAG_IN, 4)))

    for index, (argument, status, flag_in, flag_out) in enumerate(cases):
        expected = run(original, START, argument, status, flag_in, flag_out)
        actual = run(candidate, candidate.symbols[NAME], argument, status, flag_in, flag_out)
        if actual != expected:
            raise AssertionError({"case": index, "argument": hex(argument), "status": hex(status),
                "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C1894: 96 cases with arguments zero, a RAM address and random, DVDOpen statuses zero, one, -1 and random (scripted), and the record flag and output word randomized. DVDOpen (0x80092390) and func_800C03A8 are intercepted with ordered calls and arguments compared. The return value and the two flag words are compared.",
        "dependencies": [
            {"name": "DVDOpen", "address": hex(DVD_OPEN), "treatment": "decoded from the DOL bl at 0x800C18B0; intercepted; scripted status; arguments compared"},
            {"name": "func_800C03A8", "address": hex(HELPER), "treatment": "decoded from the DOL bl at 0x800C18CC and 0x800C1900; intercepted; arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c1894.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C1894 whole-routine comparisons")


if __name__ == "__main__":
    main()
