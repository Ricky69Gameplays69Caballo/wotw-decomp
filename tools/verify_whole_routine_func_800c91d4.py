"""Differentially verify the whole original routine func_800C91D4 (SDK memcmp) against the pristine DOL.

The routine makes no calls and writes no memory. Two RAM buffers are filled with random bytes, the second copied from the
first with a few random positions changed, at random (aligned and unaligned) offsets and lengths 0 to 64. The returned
value is compared for every case.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C91D4"
START = 0x800C91D4
BUF_A, BUF_B = 0x81090000, 0x81091000
REPORT = ROOT / "build/research/whole-routine-func-800c91d4-verification.json"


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

    rng = random.Random(0xC91D4)
    cases = []
    for _ in range(96):
        length = rng.choice([0, 1, 3, 4, 5, 7, 8, 9, rng.randrange(0, 65)])
        off_a = rng.randrange(0, 4)
        off_b = rng.randrange(0, 4)
        base = bytes(rng.getrandbits(8) for _ in range(length))
        other = bytearray(base)
        for _ in range(rng.choice([0, 0, 1, 2])):
            if length:
                other[rng.randrange(0, length)] = rng.getrandbits(8)
        cases.append((length, off_a, off_b, bytes(base), bytes(other), rng.getrandbits(32)))

    def run(machine, start, length, off_a, off_b, a_bytes, b_bytes):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(BUF_A + off_a, a_bytes)
        cpu.mem_write(BUF_B + off_b, b_bytes)
        cpu.reg_write(UC_PPC_REG_3, BUF_A + off_a)
        cpu.reg_write(UC_PPC_REG_4, BUF_B + off_b)
        cpu.reg_write(UC_PPC_REG_5, length)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF

    for index, (length, off_a, off_b, base, other, _seed) in enumerate(cases):
        expected = run(original, START, length, off_a, off_b, base, other)
        actual = run(candidate, candidate.symbols[NAME], length, off_a, off_b, base, other)
        if actual != expected:
            raise AssertionError({"case": index, "length": length, "expected": hex(expected),
                "actual": hex(actual)})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C91D4 (SDK memcmp): 96 cases with lengths 0 to 64, aligned and unaligned buffer offsets, equal buffers and buffers differing at one or two random positions. The returned value is compared. The routine makes no calls and writes no memory.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c91d4.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C91D4 whole-routine comparisons")


if __name__ == "__main__":
    main()
