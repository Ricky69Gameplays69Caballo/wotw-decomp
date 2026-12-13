"""Differentially verify the whole original routine at 0x800810E4 (the `sqrt` entry: single-precision bitwise square root) against the pristine DOL.

The routine makes no calls and reads no memory. Its single-precision input is loaded into f1 as the exact double bit pattern of the float
(lfs semantics, including subnormal normalisation and NaN payloads). Inputs cover zero, negative zero, infinities, NaNs, subnormals, small
and large normals, both signs, exact squares, and random bit patterns. The result in f1 is compared as its raw 64-bit register value.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800810E4"
START = 0x800810E4
R13 = 0x802613A0
REPORT = ROOT / "build/research/whole-routine-func-800810e4-verification.json"

SPECIAL = [0x00000000, 0x80000000, 0x3F800000, 0x40000000, 0x3E800000, 0x40800000, 0xBF800000, 0xC0000000,
    0x7F800000, 0xFF800000, 0x7FC00000, 0xFFC00000, 0x00000001, 0x00400000, 0x00800000, 0x7F7FFFFF,
    0x80800000, 0x41800000, 0x42C80000, 0x3F000000, 0x00FFFFFF, 0x7F000000, 0x80000001, 0x3F7FFFFF]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def single_to_double_bits(bits):
    sign = bits >> 31
    exponent = (bits >> 23) & 0xFF
    fraction = bits & 0x7FFFFF
    if exponent == 0 and fraction == 0:
        return sign << 63
    if exponent == 0:
        leading = fraction.bit_length() - 1
        double_exponent = leading - 149 + 1023
        mantissa = (fraction - (1 << leading)) << (52 - leading)
        return (sign << 63) | (double_exponent << 52) | mantissa
    if exponent == 0xFF:
        return (sign << 63) | (0x7FF << 52) | (fraction << 29)
    return (sign << 63) | ((exponent + 896) << 52) | (fraction << 29)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0x810E4)
    inputs = list(SPECIAL)
    while len(inputs) < 96:
        roll = rng.random()
        if roll < 0.55:
            inputs.append((rng.randrange(0x00800000, 0x7F800000)))
        elif roll < 0.7:
            inputs.append(rng.getrandbits(32))
        else:
            inputs.append(0x80000000 | rng.randrange(0x00800000, 0x7F800000))

    def run(machine, start, bits):
        cpu = machine.cpu
        cpu.reg_write(UC_PPC_REG_FPR1, single_to_double_bits(bits))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return cpu.reg_read(UC_PPC_REG_FPR1)

    for index_case, bits in enumerate(inputs):
        expected = run(original, START, bits)
        actual = run(candidate, candidate.symbols[NAME], bits)
        if actual != expected:
            raise AssertionError({"case": index_case, "input": hex(bits), "expected": hex(expected), "actual": hex(actual)})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {"sqrt": len(inputs)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of the sqrt entry at 0x800810E4: 96 single-precision inputs covering zero (both signs), infinities, NaNs, subnormals, the smallest and largest normals, exact squares, negative values, and random bit patterns. The routine makes no calls. The result register f1 is compared as its raw 64-bit value.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_810e4.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(inputs)} pristine-DOL sqrt (0x800810E4) whole-routine comparisons")


if __name__ == "__main__":
    main()
