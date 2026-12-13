"""Differentially verify the whole original routine func_800C2CD4 (12-byte table compaction) against the pristine DOL.

The routine makes no calls. The count word at 0x80259788 (through r13, base 0x802613A0) gives 1 to 4 entries of 12 bytes at 0x80204C9C (word
+0 active flag, +4 start, +8 size). Entries are random; about half of the cases chain adjacent entries so the merge pass fires, and about a
third have zero active flags so the compaction pass moves entries. The count 0 is excluded: the original's merge loop then never terminates.
The return value (the original count), the count word and the table are compared in full after each run.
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

NAME = "func_800C2CD4"
START = 0x800C2CD4
R13 = 0x802613A0
COUNT = 0x80259788
TABLE, TABLE_SIZE = 0x80204C9C, 0x30
REPORT = ROOT / "build/research/whole-routine-func-800c2cd4-verification.json"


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

    rng = random.Random(0x800C2CD4)
    cases = []
    for _ in range(96):
        count = rng.randrange(1, 5)
        entries = []
        start = rng.choice([0x10, 0x40, 0x100])
        for index in range(4):
            active = 0 if rng.random() < 0.35 else rng.choice([1, 1, rng.getrandbits(32)])
            size = rng.choice([0x10, 0x20, 0x40, 0x100])
            if index > 0 and rng.random() < 0.5:
                start = entries[index - 1][1] + entries[index - 1][2]
            else:
                start = rng.getrandbits(16)
            entries.append((active, start, size))
        cases.append((count, entries, rng.getrandbits(32)))

    def run(machine, start, count, entries, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(COUNT, count.to_bytes(4, "big"))
        table = bytearray()
        for active, begin, size in entries:
            table += active.to_bytes(4, "big") + begin.to_bytes(4, "big") + size.to_bytes(4, "big")
        cpu.mem_write(TABLE, bytes(table[:TABLE_SIZE]))
        cpu.reg_write(UC_PPC_REG_3, local.getrandbits(32))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, bytes(cpu.mem_read(COUNT, 4)), bytes(cpu.mem_read(TABLE, TABLE_SIZE)))

    for index_case, (count, entries, seed) in enumerate(cases):
        expected = run(original, START, count, entries, seed)
        actual = run(candidate, candidate.symbols[NAME], count, entries, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "count": count, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C2CD4: 96 cases with counts 1 to 4 (0 excluded: the original's merge loop does not terminate for it), random active flags with about a third zero, and adjacent entries chained in about half the cases so the merge pass fires. The routine makes no calls. The return value, the count word and the table are compared in full.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c2cd4.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C2CD4 whole-routine comparisons")


if __name__ == "__main__":
    main()
