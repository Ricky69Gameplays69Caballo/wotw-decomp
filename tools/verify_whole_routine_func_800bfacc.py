"""Differentially verify the whole original routine func_800BFACC against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BFACC"
START, CALLEE, CALL_SITE = 0x800BFACC, 0x800C124C, 0x800BFAD8
BLOCK = 0x802583F8
WORDS = (0x00, 0x08, 0x14, 0x52C, 0x530)
REPORT = ROOT / "build/research/whole-routine-func-800bfacc-verification.json"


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


def setup(machine, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    for offset in WORDS:
        cpu.mem_write(BLOCK + offset, struct.pack(">I", rng.getrandbits(32)))
    # Guard bytes around the five words must remain unchanged.
    for offset in (-4, 4, 0x18, 0x4C, 0x534):
        cpu.mem_write(BLOCK + offset, struct.pack(">I", rng.getrandbits(32)))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def read_state(machine):
    cpu = machine.cpu
    words = [struct.unpack(">I", bytes(cpu.mem_read(BLOCK + o, 4)))[0] for o in WORDS]
    guards = [bytes(cpu.mem_read(BLOCK + o, 4)) for o in (-4, 4, 0x18, 0x4C, 0x534)]
    return words, guards, cpu.reg_read(UC_PPC_REG_1)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, CALL_SITE) != CALLEE:
        raise AssertionError("func_800C124C call target mismatch")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    calls = {"callee": 0}

    def hook_callee(cpu, address, size, data):
        if address == CALLEE:
            calls["callee"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_callee)

    cases = 256
    for seed in range(cases):
        calls["callee"] = 0
        setup(original, seed)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"seed": seed, "reason": "original did not return"})
        expected = read_state(original)
        expected_calls = calls["callee"]
        if expected_calls != 1:
            raise AssertionError({"seed": seed, "reason": "callee call count", "calls": expected_calls})

        calls["callee"] = 0
        setup(candidate, seed)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = read_state(candidate)
        if actual != expected or calls["callee"] != expected_calls:
            raise AssertionError({"seed": seed, "expected": [expected[0], [g.hex() for g in expected[1]]],
                                  "actual": [actual[0], [g.hex() for g in actual[1]]],
                                  "calls": [expected_calls, calls["callee"]]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: cases},
        "dol_sha1": dol.sha1, "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BFACC: the call to func_800C124C is intercepted at its call boundary (once per case), the five words at 0x802583F8 offsets 0x00, 0x08, 0x14, 0x52C, 0x530 are compared to the DOL result, guard words around the block are compared unchanged, and the stack pointer and return to LR are compared.",
        "dependencies": [{"name": "func_800C124C", "address": hex(CALLEE),
            "treatment": "decoded from the DOL bl at 0x800BFAD8; intercepted at the call boundary with deterministic (no-op) effects in both executions"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bfacc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {cases} pristine-DOL func_800BFACC whole-routine comparisons")


if __name__ == "__main__":
    main()
