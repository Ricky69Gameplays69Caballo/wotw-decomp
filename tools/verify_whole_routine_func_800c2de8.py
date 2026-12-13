"""Differentially verify the whole original routine func_800C2DE8 (best-fit table allocation) against the pristine DOL.

The routine makes no calls. The count word at 0x80259788 (through r13, base 0x802613A0) gives 0 to 4 table entries of 12 bytes at 0x80204C9C
(first word, second word, size). Entries have a zero first word in about a quarter of cases, sizes from a fixed set that spans the 0x3FFF
remainder threshold, and random second words. The request is 0 to 0x8000 bytes. The output record at 0x81130100 (12 bytes), the count, the
table and the return value are compared in full after each run.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C2DE8"
START = 0x800C2DE8
R13 = 0x802613A0
COUNT = 0x80259788
TABLE, TABLE_SIZE = 0x80204C9C, 0x30
OUTPUT, OUTPUT_SIZE = 0x81130100, 0x0C
REPORT = ROOT / "build/research/whole-routine-func-800c2de8-verification.json"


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

    rng = random.Random(0x800C2DE8)
    sizes = [0x0, 0x10, 0x40, 0x100, 0x3FF0, 0x4000, 0x4010, 0x8000, 0x10000]
    cases = []
    for _ in range(96):
        count = rng.randrange(0, 5)
        entries = []
        for _ in range(4):
            first = 0 if rng.random() < 0.25 else rng.getrandbits(32) | 1
            entries.append((first, rng.getrandbits(32), rng.choice(sizes)))
        request = rng.choice([0, 0x10, 0x40, 0x100, 0x3F00, 0x4000, 0x7000, 0x8000, rng.randrange(0, 0x8000)])
        cases.append((count, entries, request, rng.getrandbits(32)))

    def run(machine, start, count, entries, request, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(COUNT, count.to_bytes(4, "big"))
        table = bytearray()
        for first, second, size in entries:
            table += first.to_bytes(4, "big") + second.to_bytes(4, "big") + size.to_bytes(4, "big")
        cpu.mem_write(TABLE, bytes(table[:TABLE_SIZE]))
        cpu.mem_write(OUTPUT, bytes(local.getrandbits(8) for _ in range(OUTPUT_SIZE)))
        cpu.reg_write(UC_PPC_REG_3, request)
        cpu.reg_write(UC_PPC_REG_4, OUTPUT)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, bytes(cpu.mem_read(OUTPUT, OUTPUT_SIZE)),
            bytes(cpu.mem_read(COUNT, 4)), bytes(cpu.mem_read(TABLE, TABLE_SIZE)))

    outcomes = {"none": 0, "whole": 0, "split": 0}
    for index_case, (count, entries, request, seed) in enumerate(cases):
        expected = run(original, START, count, entries, request, seed)
        actual = run(candidate, candidate.symbols[NAME], count, entries, request, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "count": count, "request": request,
                "expected": expected[0], "actual": actual[0]})
        if expected[0] == 0:
            outcomes["none"] += 1
        else:
            remainder_small = any(size - request <= 0x3FFF and size >= request
                for first, second, size in entries[:count] if first != 0)
            outcomes["whole" if remainder_small else "split"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C2DE8: 96 cases with 0 to 4 table entries (zero first words in about a quarter, sizes spanning the 0x3FFF remainder threshold), requests of 0 to 0x8000 bytes, and random output-record and second words. The routine makes no calls. The return value, the output record, the count word and the table are compared in full. Outcomes: " + json.dumps(outcomes) + ".",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c2de8.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C2DE8 whole-routine comparisons; outcomes {outcomes}")


if __name__ == "__main__":
    main()
