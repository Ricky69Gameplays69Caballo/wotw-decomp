"""Differentially verify the whole original routine DummyLen (tick-seeded generator) against the pristine DOL.

OSGetTick (0x8008E860) is the only callee. Its bl sites are decoded from the DOL and asserted (0x800A292C and 0x800A295C). The
tick is an external input, so each case scripts the sequence of tick values returned: eleven values at most, since the routine
reads the tick once at entry and at most ten times in its retry loop. The tick reads are recorded in order (count only), and the
returned value, the state word at 0x80259638 (through r13, base 0x802613A0) and the tick count are compared after each run.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "DummyLen"
START = 0x800A290C
TICK = 0x8008E860
CALL_SITES = [0x800A292C, 0x800A295C]
R13 = 0x802613A0
STATE = 0x80259638
REPORT = ROOT / "build/research/whole-routine-dummylen-verification.json"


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
        if branch_target(dol, site) != TICK:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"ticks": [], "reads": 0}

    def hook(cpu, address, size, data):
        if address != TICK:
            return
        state["reads"] += 1
        value = state["ticks"].pop(0) if state["ticks"] else 0
        cpu.reg_write(UC_PPC_REG_3, value)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xD0AD)
    cases = []
    for _ in range(96):
        ticks = [rng.getrandbits(32) for _ in range(11)]
        if rng.random() < 0.5:
            ticks = [(t & 0xFFFF0000) | 0x0000 for t in ticks]
        cases.append((ticks, rng.getrandbits(32)))

    def run(machine, start, ticks, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["ticks"] = list(ticks)
        state["reads"] = 0
        cpu.mem_write(STATE, local.getrandbits(32).to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=200000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, state["reads"], bytes(cpu.mem_read(STATE, 4)))

    values = {}
    for index_case, (ticks, seed) in enumerate(cases):
        expected = run(original, START, ticks, seed)
        actual = run(candidate, candidate.symbols[NAME], ticks, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected[0], "actual": actual[0]})
        values[expected[0]] = values.get(expected[0], 0) + 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of DummyLen: 96 cases with eleven scripted OSGetTick values per case (random, and half with the low 16 bits cleared), and a random initial state word. OSGetTick (0x8008E860) is intercepted at the decoded bl sites 0x800A292C and 0x800A295C; the tick count, the returned value and the state word at 0x80259638 are compared. Distinct return values seen: " + str(len(values)) + ".",
        "dependencies": [
            {"name": "OSGetTick", "address": hex(TICK), "treatment": "decoded from DOL bl at 0x800A292C and 0x800A295C; intercepted; scripted tick values"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_dummylen.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL DummyLen whole-routine comparisons; distinct returns {len(values)}")


if __name__ == "__main__":
    main()
