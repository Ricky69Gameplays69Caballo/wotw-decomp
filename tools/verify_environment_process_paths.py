"""Differentially verify the inactive/state-1 object-table path in func_80031FBC."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func80031FBCInactiveAndState1Path"
START = 0x80031FBC
ENV = 0x81300000
ENV_SIZE = 0x60000
TABLE = 0x22AC
STRIDE = 0x1BB0
COUNT = 50
REPORT = ROOT / "build/research/environment-process-paths-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def seed_machine(machine, case_index, active_slot, counter, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0xA5000000 | (i << 12) | case_index) & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    rng = random.Random(seed)
    body = bytearray([seed & 0xFF]) * ENV_SIZE
    for slot in range(COUNT):
        base = TABLE + slot * STRIDE
        body[base + 0x1BA4] = 0
        body[base + 0x1BAC] = rng.randrange(256)
    if active_slot is not None:
        base = TABLE + active_slot * STRIDE
        body[base + 0x1BA4] = 1
        body[base + 0x1BAC] = counter
    cpu.mem_write(ENV, bytes(body))
    cpu.reg_write(UC_PPC_REG_3, ENV)


def execute(machine, address, label):
    cpu = machine.cpu
    cpu.ctl_flush_tb()
    cpu.emu_start(address, STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{label} did not return within instruction budget")
    return (bytes(cpu.mem_read(ENV, ENV_SIZE)),
            tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)),
            cpu.reg_read(UC_PPC_REG_1))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n')
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "environment_process_paths")
    original = PowerPCMachine(dol, {"original": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    cases = []
    boundaries = (0, 1, 2, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127,
                  128, 250, 251, 252, 253, 254, 255)
    for slot in range(COUNT):
        for value in boundaries:
            cases.append((slot, value))
    for slot in (0, 24, 49):
        for value in range(256):
            cases.append((slot, value))
    rng = random.Random(0x31FBC)
    for _ in range(512):
        cases.append((rng.randrange(COUNT), rng.randrange(256)))
    for n, (slot, counter) in enumerate(cases):
        seed = 0x80031FBC + n
        seed_machine(original, n, slot, counter, seed)
        expected = execute(original, START, "original")
        seed_machine(candidate, n, slot, counter, seed)
        actual = execute(candidate, candidate.symbols[NAME], "candidate")
        if actual != expected:
            raise AssertionError(f"case {n}, slot {slot}, counter {counter}: mismatch")
    # Exercise several state-1 records in one full 50-entry traversal.
    for n in range(32):
        seed = 0x51A7E + n
        active = [(rng.randrange(COUNT), rng.randrange(256)) for _ in range(8)]
        seed_machine(original, n, None, 0, seed)
        body = bytearray(original.cpu.mem_read(ENV, ENV_SIZE))
        for slot, value in active:
            base = TABLE + slot * STRIDE
            body[base + 0x1BA4] = 1
            body[base + 0x1BAC] = value
        original.cpu.mem_write(ENV, bytes(body))
        expected = execute(original, START, "original-multi")
        seed_machine(candidate, n, None, 0, seed)
        candidate.cpu.mem_write(ENV, bytes(body))
        actual = execute(candidate, candidate.symbols[NAME], "candidate-multi")
        if actual != expected:
            raise AssertionError(f"multi-active case {n}: mismatch")
    source = ROOT / "research/environment_process_paths.cpp"
    link = ROOT / "research/environment_process_paths.ld"
    verifier = Path(__file__)
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "cases": len(cases) + 32,
        "scope": "Full pristine-DOL func_80031FBC executions with all 50 object states set to 0 except one or more state-1 entries. Compares the complete 0x60000-byte environment buffer, r14-r31, and r1. Other object states and their branch behavior are outside the claim.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          str(source.relative_to(ROOT)): sha(source),
                          str(link.relative_to(ROOT)): sha(link),
                          str(verifier.relative_to(ROOT)): sha(verifier)},
        "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": sha(elf),
        "compile_commands": commands,
        "boundary_counters": list(boundaries),
        "exhaustive_counter_slots": [0, 24, 49],
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "cases": report["cases"], "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
