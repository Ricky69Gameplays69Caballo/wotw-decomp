"""Differentially verify the whole original routine func_8009FCC0 (format predicate with a table divide) against the pristine DOL.

The routine makes no calls. Each case writes the eight-word table at 0x80186FC8 (zero, small and large values) and the halfword at
0x80259630 (0xFFFF in about half the cases), then runs the routine on an argument. Arguments include the special value 0x80000004,
values with the top 16 bits set or clear, low-bit patterns, and the byte masks 0x04 to 0x80 and others, so every branch is taken.
The return value and the table and halfword memory are compared after each run.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8009FCC0"
START = 0x8009FCC0
R13 = 0x802613A0
TABLE, TABLE_SIZE = 0x80186FC8, 0x20
HALFWORD = 0x80259630
REPORT = ROOT / "build/research/whole-routine-func-8009fcc0-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0x8009FCC0)
    cases = []
    for _ in range(96):
        kind = rng.random()
        if kind < 0.2:
            argument = 0x80000004
        elif kind < 0.4:
            argument = (rng.getrandbits(16) << 16) | rng.choice([0, 4, 8, 0x10, 0x20, 0x40, 0x80, 0xFC, 0x0C]) | rng.choice([0, 0, 1, 2, 3])
        elif kind < 0.6:
            argument = rng.choice([4, 8, 0x10, 0x20, 0x40, 0x80, 0xFC]) | (rng.getrandbits(23) << 9) & 0xFFFFFE00
        else:
            argument = rng.getrandbits(32)
        table = [rng.choice([0, 0, 1, 3, 0x20, 0x100, 0x400, rng.getrandbits(32)]) for _ in range(TABLE_SIZE // 4)]
        if rng.random() < 0.6:
            # Success-path bias: top 16 bits clear, low bits clear, a mask in the accepted set, and a small table word.
            argument = rng.choice([4, 8, 0x10, 0x20, 0x40, 0x80]) | (rng.getrandbits(7) << 9)
            table[(argument >> 11) & 7] = rng.choice([1, 3, 0x20, 0x100, 0x1000, 0x10000])
        halfword = 0xFFFF if rng.random() < 0.5 else rng.getrandbits(16)
        cases.append((argument, table, halfword))

    def run(machine, start, argument, table, halfword):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(TABLE, b"".join(v.to_bytes(4, "big") for v in table))
        cpu.mem_write(HALFWORD, halfword.to_bytes(2, "big"))
        cpu.reg_write(UC_PPC_REG_3, argument)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, bytes(cpu.mem_read(TABLE, TABLE_SIZE)),
            bytes(cpu.mem_read(HALFWORD, 2)))

    results = {0: 0, 1: 0}
    for index_case, (argument, table, halfword) in enumerate(cases):
        expected = run(original, START, argument, table, halfword)
        actual = run(candidate, candidate.symbols[NAME], argument, table, halfword)
        if actual != expected:
            raise AssertionError({"case": index_case, "argument": hex(argument), "expected": expected[0], "actual": actual[0]})
        results[expected[0]] = results.get(expected[0], 0) + 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8009FCC0: 96 cases with the special argument 0x80000004, top-16-bit values, low-bit patterns, byte masks 0x04 to 0x80 and others, random table words (zero, small, large) and a halfword that is 0xFFFF in about half the cases. The routine makes no calls. The return value, the table and the halfword are compared in full. Return counts: " + json.dumps({str(k): v for k, v in sorted(results.items())}) + ".",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8009fcc0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8009FCC0 whole-routine comparisons; returns {dict(sorted(results.items()))}")


if __name__ == "__main__":
    main()
