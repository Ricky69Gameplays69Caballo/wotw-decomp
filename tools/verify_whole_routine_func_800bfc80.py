"""Differentially verify the whole original routine func_800BFC80 (one-shot latch) against the pristine DOL."""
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

NAME = "func_800BFC80"
START, CALLEE, CALL_SITE = 0x800BFC80, 0x800C152C, 0x800BFCB4
BLOCK = 0x802583F8
GUARDS = (-4, 8, 0x0C, 0x14, 0x520, 0x530)
REPORT = ROOT / "build/research/whole-routine-func-800bfc80-verification.json"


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


def setup(machine, word0, word4, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(BLOCK, struct.pack(">I", word0))
    cpu.mem_write(BLOCK + 4, struct.pack(">I", word4))
    for offset in GUARDS:
        cpu.mem_write(BLOCK + offset, struct.pack(">I", rng.getrandbits(32)))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def read_state(machine):
    cpu = machine.cpu
    words = [bytes(cpu.mem_read(BLOCK + o, 4)) for o in (0, 4)]
    guards = [bytes(cpu.mem_read(BLOCK + o, 4)) for o in GUARDS]
    return words, guards, cpu.reg_read(UC_PPC_REG_1)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, CALL_SITE) != CALLEE:
        raise AssertionError("func_800C152C call target mismatch")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    counts = {"calls": 0}

    def hook_callee(cpu, address, size, data):
        if address == CALLEE:
            counts["calls"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_callee)

    rng = random.Random(0xBFC80)
    values0 = [0, 1, 2, 0xFFFFFFFF, 0x80000000, rng.getrandbits(32)]
    values4 = [0, 1, 2, 0xFFFFFFFF, rng.getrandbits(32)]
    cases = [(a, b, s) for s, (a, b) in enumerate((a, b) for a in values0 for b in values4)]
    cases += [(rng.choice(values0 + [rng.getrandbits(32)]), rng.choice(values4), 1000 + i)
              for i in range(512)]

    total_calls = 0
    for word0, word4, seed in cases:
        counts["calls"] = 0
        setup(original, word0, word4, seed)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": [word0, word4], "reason": "original did not return"})
        expected = read_state(original)
        expected_calls = counts["calls"]
        total_calls += expected_calls

        counts["calls"] = 0
        setup(candidate, word0, word4, seed)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = read_state(candidate)
        if actual != expected or counts["calls"] != expected_calls:
            raise AssertionError({"case": [word0, word4], "reason": "state or call mismatch",
                                  "calls": [expected_calls, counts["calls"]]})

    cases_total = len(cases)
    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: cases_total},
        "dol_sha1": dol.sha1, "address": hex(START), "routes": ["return via LR"],
        "callee_calls_in_original": total_calls,
        "scope": "Whole-routine differential check of func_800BFC80: the latch over words +0 and +4 of the 0x802583F8 block for all combinations of zero, one, and random values, with func_800C152C intercepted at its call boundary (call count compared), guard words compared, and stack pointer and return through LR compared.",
        "dependencies": [{"name": "func_800C152C", "address": hex(CALLEE),
            "treatment": "decoded from the DOL bl at 0x800BFCB4; intercepted at the call boundary; call count compared in both executions"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bfc80.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {cases_total} pristine-DOL func_800BFC80 whole-routine comparisons ({total_calls} callee calls)")


if __name__ == "__main__":
    main()
