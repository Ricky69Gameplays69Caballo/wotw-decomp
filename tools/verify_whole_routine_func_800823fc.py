"""Differentially verify the whole original routine func_800823FC (float scale by 2^n) against the pristine DOL.

The integer argument n is in r3 and the single-precision value is in f1 as the exact double bit pattern of the float (lfs
semantics). The routine calls func_80082518 (sign transfer) at the two bl sites 0x800824C4 and 0x800824D8, decoded and asserted
here; it runs natively in the original and is ported inline in the candidate. The result in f1 is compared as its raw 64-bit
value. The cases cover zero, negative zero, infinities, NaNs, subnormals, normal values across the exponent range, and random bit
patterns, with n drawn from the clamp boundaries (-50000, 50000, the exponent limits) and from random values.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_3, UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800823FC"
START = 0x800823FC
COPY_SIGN = 0x80082518
CALL_SITES = (0x800824C4, 0x800824D8)
R13 = 0x802613A0
REPORT = ROOT / "build/research/whole-routine-func-800823fc-verification.json"

N_BOUNDARY = [0, 1, -1, 23, 24, 127, 128, 254, 255, -24, -25, -26, -126, -127, -149, -150, 49999, 50000, 50001, -49999,
    -50000, -50001, 1000, -1000, 0x7FFFFFFF, -0x80000000]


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


SPECIAL = [0x00000000, 0x80000000, 0x7F800000, 0xFF800000, 0x7FC00000, 0xFFC00000, 0x00000001, 0x80000001, 0x007FFFFF,
    0x807FFFFF, 0x3F800000, 0xBF800000, 0x3F000000, 0x40400000, 0x41200000, 0xC1200000, 0x00800000, 0x80800000,
    0x01000000, 0x0D000000, 0x33000000, 0x4C000000, 0x7F7FFFFF, 0xFF7FFFFF, 0x1A000000, 0x00400000]


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    for site in CALL_SITES:
        if branch_target(dol, site) != COPY_SIGN:
            raise AssertionError({"call site": hex(site), "target": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0x823FC)
    cases = []
    for bits in SPECIAL:
        cases.append((bits, rng.choice(N_BOUNDARY)))
    while len(cases) < 96:
        roll = rng.random()
        if roll < 0.15:
            bits = rng.getrandbits(32)
        elif roll < 0.25:
            bits = (rng.getrandbits(1) << 31) | rng.getrandbits(23)
        else:
            bits = (rng.getrandbits(1) << 31) | (rng.randrange(1, 255) << 23) | rng.getrandbits(23)
        if rng.random() < 0.5:
            count = rng.choice(N_BOUNDARY)
        else:
            count = rng.randrange(-300, 300)
        cases.append((bits, count))

    def run(machine, start, bits, count):
        cpu = machine.cpu
        cpu.reg_write(UC_PPC_REG_FPR1, single_to_double_bits(bits))
        cpu.reg_write(UC_PPC_REG_3, count & 0xFFFFFFFF)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return cpu.reg_read(UC_PPC_REG_FPR1)

    for index_case, (bits, count) in enumerate(cases):
        expected = run(original, START, bits, count)
        actual = run(candidate, candidate.symbols[NAME], bits, count)
        if actual != expected:
            raise AssertionError({"case": index_case, "input": hex(bits), "count": count, "expected": hex(expected),
                "actual": hex(actual)})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800823FC: 96 cases of an integer count in r3 and a single-precision value in f1, covering zero, negative zero, infinities, NaNs, subnormals, normal values across the exponent range, the clamp boundaries at -50000 and 50000, and random bit patterns. The routine calls func_80082518 at 0x800824C4 and 0x800824D8 (decoded and asserted); it runs natively in the original and is ported inline in the candidate. The result register f1 is compared as its raw 64-bit value.",
        "dependencies": [
            {"name": "func_80082518", "address": hex(COPY_SIGN), "treatment": "decoded from DOL bl at 0x800824C4 and 0x800824D8; executes natively in the original; ported inline as CopySignSingle"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800823fc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800823FC whole-routine comparisons")


if __name__ == "__main__":
    main()
