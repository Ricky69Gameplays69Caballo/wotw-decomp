"""Differentially verify the whole original routine func_800BFA78 (float clamp) against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC, UC_PPC_REG_FPR1)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BFA78"
START, CALLEE, CALL_SITE = 0x800BFA78, 0x800C1480, 0x800BFAB8
GLOBAL, LOWER_ADDR, UPPER_ADDR = 0x80258420, 0x800F8C84, 0x800F8C88
REPORT = ROOT / "build/research/whole-routine-func-800bfa78-verification.json"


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


def float_bits_to_fpr(bits):
    value = struct.unpack(">f", struct.pack(">I", bits & 0xFFFFFFFF))[0]
    return struct.unpack(">Q", struct.pack(">d", value))[0]


def fpr_to_float_bits(fpr):
    value = struct.unpack(">d", struct.pack(">Q", fpr))[0]
    return struct.unpack(">I", struct.pack(">f", value))[0]


def setup(machine, arg_bits, lower_bits, upper_bits, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(LOWER_ADDR, struct.pack(">I", lower_bits))
    cpu.mem_write(UPPER_ADDR, struct.pack(">I", upper_bits))
    cpu.mem_write(GLOBAL - 4, struct.pack(">I", rng.getrandbits(32)))
    cpu.mem_write(GLOBAL, struct.pack(">I", rng.getrandbits(32)))
    cpu.mem_write(GLOBAL + 4, struct.pack(">I", rng.getrandbits(32)))
    cpu.reg_write(UC_PPC_REG_FPR1, float_bits_to_fpr(arg_bits))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, CALL_SITE) != CALLEE:
        raise AssertionError("func_800C1480 call target mismatch")
    lower_bits = struct.unpack(">I", dol.read(LOWER_ADDR, 4))[0]
    upper_bits = struct.unpack(">I", dol.read(UPPER_ADDR, 4))[0]
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    record = {"calls": []}

    def hook_callee(cpu, address, size, data):
        if address == CALLEE:
            record["calls"].append(fpr_to_float_bits(cpu.reg_read(UC_PPC_REG_FPR1)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_callee)

    rng = random.Random(0xBFA78)
    special = [0x00000000, 0x80000000, 0x7F800000, 0xFF800000, 0x7FC00000, 0xFFC00000,
               0x00000001, 0x80000001, lower_bits, upper_bits,
               (lower_bits + 1) & 0xFFFFFFFF, (lower_bits - 1) & 0xFFFFFFFF,
               (upper_bits + 1) & 0xFFFFFFFF, (upper_bits - 1) & 0xFFFFFFFF,
               0x3F800000, 0xC2C80000, 0x42C80000]
    inputs = list(special) + [rng.getrandbits(32) for _ in range(2000)]
    for index, bits in enumerate(inputs):
        seed = index
        record["calls"] = []
        setup(original, bits, lower_bits, upper_bits, seed)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"input": hex(bits), "reason": "original did not return"})
        expected = (bytes(original.cpu.mem_read(GLOBAL - 4, 12)), list(record["calls"]),
                    original.cpu.reg_read(UC_PPC_REG_1))
        expected_calls = len(record["calls"])
        if expected_calls != 1:
            raise AssertionError({"input": hex(bits), "reason": "callee count", "calls": expected_calls})

        record["calls"] = []
        setup(candidate, bits, lower_bits, upper_bits, seed)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = (bytes(candidate.cpu.mem_read(GLOBAL - 4, 12)), list(record["calls"]),
                  candidate.cpu.reg_read(UC_PPC_REG_1))
        if actual != expected:
            raise AssertionError({"input": hex(bits), "expected": [expected[0].hex(), expected[1]],
                                  "actual": [actual[0].hex(), actual[1]]})

    cases = len(inputs)
    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: cases},
        "dol_sha1": dol.sha1, "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BFA78: the float argument in f1 is clamped to the DOL bounds at 0x800F8C84 and 0x800F8C88 with NaN passing through; the clamped value is stored to 0x80258420 (neighbour words compared); func_800C1480 is intercepted once per case with its f1 argument recorded and compared; stack pointer and return through LR compared.",
        "dependencies": [{"name": "func_800C1480", "address": hex(CALLEE),
            "treatment": "decoded from the DOL bl at 0x800BFAB8; intercepted at the call boundary; its f1 argument is compared in both executions"}],
        "constants_from_dol": {hex(LOWER_ADDR): hex(lower_bits), hex(UPPER_ADDR): hex(upper_bits)},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bfa78.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {cases} pristine-DOL func_800BFA78 whole-routine comparisons")


if __name__ == "__main__":
    main()
