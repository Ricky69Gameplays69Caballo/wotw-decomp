"""Differentially verify the whole original routine fun_80088FC0 (decrementer handler registration) against the pristine
DOL.

__OSGetExceptionHandler, __OSSetExceptionHandler and OSRegisterResetFunction are intercepted at their call boundaries.
The handler query returns a scripted value (the decrementer handler half of the time). The events and the two words at
0x802599E0 are compared in full.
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

NAME = "fun_80088FC0"
START = 0x80088FC0
CALLS = {0x80088FD0: 0x80088E24, 0x80088FF8: 0x80088E08, 0x80089004: 0x8008BBBC}
GET, SET, REGISTER = 0x80088E24, 0x80088E08, 0x8008BBBC
DECREMENTER = 0x8008962C   # lis 0x8009 with addi -0x69D4
WORDS = 0x802599E0
R13 = 0x802613A0   # stw off(r13) with displacement 0x8640 (-0x79C0) reaches 0x802599E0
REPORT = ROOT / "build/research/whole-routine-fun-80088fc0-verification.json"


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
    state = {"events": [], "handler": DECREMENTER}

    def hook(cpu, address, size, data):
        if address == GET:
            cpu.reg_write(UC_PPC_REG_0 + 3, state["handler"])
            state["events"].append(("get", cpu.reg_read(UC_PPC_REG_3)))
        elif address == SET:
            state["events"].append(("set", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == REGISTER:
            state["events"].append(("register", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x88FC0)
    cases = []
    for _ in range(96):
        handler = DECREMENTER if rng.random() < 0.5 else rng.choice([0, 0x80000500, DECREMENTER + 4, rng.getrandbits(32)])
        seed = rng.getrandbits(32)
        cases.append((handler, seed))

    def run(machine, start, handler, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(WORDS, bytes(local.getrandbits(8) for _ in range(8)))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["handler"] = handler
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(WORDS, 8)))

    for index, (handler, seed) in enumerate(cases):
        expected = run(original, START, handler, seed)
        actual = run(candidate, candidate.symbols[NAME], handler, seed)
        if actual != expected:
            raise AssertionError({"case": index, "handler": hex(handler), "expected": expected[0],
                "actual": actual[0], "expected_words": expected[1].hex(), "actual_words": actual[1].hex()})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of fun_80088FC0: __OSGetExceptionHandler (0x80088E24) returns a scripted handler (the decrementer handler half of the time); when it differs, __OSSetExceptionHandler (0x80088E08) is called with (8, 0x8009962C) and OSRegisterResetFunction (0x8008ABBC) with 0x801845A0. The ordered calls and arguments are compared, and the two words at 0x802599E0 are compared in full.",
        "dependencies": [
            {"name": "__OSGetExceptionHandler", "address": hex(GET), "treatment": "decoded from the DOL bl at 0x80088FD0; intercepted; scripted return"},
            {"name": "__OSSetExceptionHandler", "address": hex(SET), "treatment": "decoded from the DOL bl at 0x80088FF8; intercepted; arguments compared"},
            {"name": "OSRegisterResetFunction", "address": hex(REGISTER), "treatment": "decoded from the DOL bl at 0x80089004; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_fun_80088fc0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL fun_80088FC0 whole-routine comparisons")


if __name__ == "__main__":
    main()
