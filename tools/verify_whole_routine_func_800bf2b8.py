"""Differentially verify the whole original routine func_800BF2B8 (indexed block copy and counter update) against the
pristine DOL.

The routine makes no calls. The counter at 0x80259700 is read through r13 (small-data base 0x802613A0). Counter values
0 to 8 select a 0x338-byte source block in a table at 0x80254D40. The destination block (0x80254840), the source table,
the counter and the flag word are compared in full after each run.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BF2B8"
START = 0x800BF2B8
R13 = 0x802613A0
COUNTER, FLAG = 0x80259700, 0x80259704
DEST, DEST_SIZE = 0x80254840, 0x338
SRC, SRC_SIZE = 0x80254D40, 0x338 * 9
REPORT = ROOT / "build/research/whole-routine-func-800bf2b8-verification.json"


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

    rng = random.Random(0xBF2B8)
    cases = [(counter, rng.getrandbits(32)) for counter in range(0, 9)]
    cases += [(rng.randrange(0, 9), rng.getrandbits(32)) for _ in range(88)]

    def run(machine, start, counter, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(DEST, bytes(local.getrandbits(8) for _ in range(DEST_SIZE)))
        cpu.mem_write(SRC, bytes(local.getrandbits(8) for _ in range(SRC_SIZE)))
        cpu.mem_write(COUNTER, counter.to_bytes(4, "big"))
        cpu.mem_write(FLAG, local.getrandbits(32).to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (bytes(cpu.mem_read(DEST, DEST_SIZE)), bytes(cpu.mem_read(SRC, SRC_SIZE)),
                bytes(cpu.mem_read(COUNTER, 8)))

    for index, (counter, seed) in enumerate(cases):
        expected = run(original, START, counter, seed)
        actual = run(candidate, candidate.symbols[NAME], counter, seed)
        if actual != expected:
            raise AssertionError({"case": index, "counter": counter})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BF2B8 (no calls): counter values 0 to 8 (through r13) and random source and destination contents. The 0x338-byte destination, the 9-block source table, and the counter and flag words (0x80259700..0x80259708) are compared in full.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bf2b8.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BF2B8 whole-routine comparisons")


if __name__ == "__main__":
    main()
