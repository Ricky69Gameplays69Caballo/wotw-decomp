"""Differentially verify the whole original routine func_800CBDB4 (signed halfword accumulation into globals) against the
pristine DOL.

The routine makes no calls. Its nine global words (through r13, small-data base 0x802613A0 for displacement -0x7C48..)
are randomized along with an object block at 0x81100000 whose halfwords at +0x52..+0x62 are signed random values
(including extremes). The globals and the object block are compared in full after each run.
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

NAME = "func_800CBDB4"
START = 0x800CBDB4
R13 = 0x802613A0
GLOBALS = [0x80259E50, 0x80259E54, 0x80259E58, 0x80259E5C, 0x80259E60, 0x80259E64, 0x80259E68, 0x80259E6C,
           0x80259E70]
OBJECT, OBJECT_SIZE = 0x81100000, 0x80
REPORT = ROOT / "build/research/whole-routine-func-800cbdb4-verification.json"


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

    rng = random.Random(0xCBDB4)
    cases = []
    for _ in range(96):
        seed = rng.getrandbits(32)
        cases.append(seed)

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        for g in GLOBALS:
            cpu.mem_write(g, local.getrandbits(32).to_bytes(4, "big"))
        cpu.mem_write(OBJECT, bytes(local.getrandbits(8) for _ in range(OBJECT_SIZE)))
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (bytes(cpu.mem_read(GLOBALS[0], 0x40)), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)))

    for index, seed in enumerate(cases):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index, "seed": seed})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800CBDB4 (no calls): 96 random cases with random globals (nine words at 0x80259E50..0x80259E70) and a random object block with signed halfword fields at +0x52..+0x62. The globals and the object block are compared in full.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800cbdb4.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800CBDB4 whole-routine comparisons")


if __name__ == "__main__":
    main()
