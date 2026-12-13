"""Differentially verify the whole original routine func_80082334 (single-precision round-toward-zero helper) against the pristine DOL.

The routine makes no calls. Its single-precision input is loaded into f1 as the exact double bit pattern of the float (lfs
semantics, including subnormal normalization and NaN/infinity payloads). The result in f1 is compared as its raw 64-bit
register value, so the comparison is exact. The cases cover zero, negative zero, infinities, NaNs, subnormals, values with and
without fractions across the exponent range, the boundary values near 1 and 2^23, and random bit patterns. The constants at
0x80259490 (1e30f) and 0x80259494 (0.0f) are read from the DOL by the routine itself.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_80082334"
START = 0x80082334
R13 = 0x802613A0
REPORT = ROOT / "build/research/whole-routine-func-80082334-verification.json"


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


SPECIAL = [0x00000000, 0x80000000, 0x7F800000, 0xFF800000, 0x7FC00000, 0xFFC00000, 0x00000001, 0x007FFFFF,
    0x3F800000, 0xBF800000, 0x3F000000, 0xBF000000, 0x40600000, 0xC0600000, 0x4B000000, 0x4B800000, 0xCB000000,
    0x4A800000, 0x71149F2C, 0x7149F2CA, 0xF149F2CA, 0x41C80000, 0xC1C80000, 0x3F7FFFFF, 0xBF7FFFFF, 0x49742400,
    0xC9742400]


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0x82334)
    inputs = list(SPECIAL)
    while len(inputs) < 96:
        if rng.random() < 0.5:
            inputs.append(rng.getrandbits(32))
        else:
            exponent = rng.randrange(100, 160)
            fraction = rng.getrandbits(23)
            sign = rng.getrandbits(1)
            inputs.append((sign << 31) | (exponent << 23) | fraction)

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
    report = {"status": "passed", "calls_compared": {NAME: len(inputs)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_80082334: 96 single-precision inputs covering zero, negative zero, infinities, NaNs, subnormals, the exponent range 100 to 159, values near 1 and 2^23, and random bit patterns. The routine makes no calls and reads the constants 1e30f and 0.0f from the DOL. The result register f1 is compared as its raw 64-bit value.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_80082334.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(inputs)} pristine-DOL func_80082334 whole-routine comparisons")


if __name__ == "__main__":
    main()
