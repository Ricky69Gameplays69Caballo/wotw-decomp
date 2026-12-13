"""Differentially verify the state-3 subtype-1 timer and threshold transition."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func80031FBCState3TimedTransitionPath"
START = 0x80031FBC
ENV = 0x81300000
ENV_SIZE = 0x60000
TABLE = 0x22AC
STRIDE = 0x1BB0
COUNT = 50
INTERVAL = 0x800FC960
DELTA = 0x800F37C4
REPORT = ROOT / "build/research/environment-state3-timed-transition-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(machine, start, slot, timer, interval, float_bits, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0x3A000000 | (i << 12) | case) & 0xFFFFFFFF)
    for i in range(25, 32):
        cpu.reg_write(UC_PPC_REG_FPR1 + i - 1, 0x3FF0000000000000 + i + case)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    body = bytearray([0xA5]) * ENV_SIZE
    for n in range(COUNT):
        off = TABLE + n * STRIDE
        body[off + 0x1BA4] = 0
        body[off + 0x1BA0:off + 0x1BA4] = struct.pack(">I", (case * 31 + n) & 0xFFFFFFFF)
    off = TABLE + slot * STRIDE
    body[off + 0x1BA4] = 3
    body[off + 0x1BA7] = 1
    body[off + 0x1BA0:off + 0x1BA4] = struct.pack(">I", timer)
    body[off + 0x1B7C:off + 0x1B80] = struct.pack(">I", float_bits)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(INTERVAL, struct.pack(">I", interval))
    cpu.reg_write(UC_PPC_REG_3, ENV)
    cpu.ctl_flush_tb()
    cpu.emu_start(start, STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("execution did not return within instruction budget")
    return (bytes(cpu.mem_read(ENV, ENV_SIZE)),
            tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)),
            tuple(cpu.reg_read(UC_PPC_REG_FPR1 + i - 1) for i in range(25, 32)),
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
    for slot in range(COUNT):
        for timer in (0, 1, 13, 14, 15, 16, 29, 30, 44, 45, 0xFFFFFFFE, 0xFFFFFFFF):
            cases.append((slot, timer, 1, 0x3F800000))
    for slot in (0, 24, 49):
        for interval in (0, 1, 2, 7, 0x10000000, 0xFFFFFFFF):
            for timer in (0, 1, 14, 15, 29, 30, 44, 45, 0xFFFFFFFF):
                cases.append((slot, timer, interval, 0x41200000))
    rng = random.Random(0x32300)
    finite_float_bits = (0, 0x3F800000, 0xBF800000, 0x41200000,
                         0xC1200000, 0x7F7FFFFF, 0xFF7FFFFF)
    for _ in range(256):
        cases.append((rng.randrange(COUNT), rng.randrange(0x100000000),
                      rng.randrange(0x100000000), rng.choice(finite_float_bits)))
    for n, (slot, timer, interval, float_bits) in enumerate(cases):
        expected = run(original, START, slot, timer, interval, float_bits, n)
        actual = run(candidate, candidate.symbols[NAME], slot, timer, interval, float_bits, n)
        if expected != actual:
            raise AssertionError(f"case {n}, slot={slot}, timer={timer:#x}, interval={interval:#x}")
    source = ROOT / "research/environment_process_paths.cpp"
    link = ROOT / "research/environment_process_paths.ld"
    verifier = Path(__file__)
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "scope": "Full pristine-DOL func_80031FBC executions with one state-3/subtype-1 object and 49 state-0 objects. Tests timer increment, float increment, wrapped global threshold calculation, and both sides of the state-9 transition; compares the full 0x60000-byte environment fixture, r14-r31, and stack pointer.",
        "global_interval_address": f"0x{INTERVAL:08X}", "float_increment_address": f"0x{DELTA:08X}",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          str(source.relative_to(ROOT)): sha(source),
                          str(link.relative_to(ROOT)): sha(link),
                          str(verifier.relative_to(ROOT)): sha(verifier)},
        "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": sha(elf),
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
