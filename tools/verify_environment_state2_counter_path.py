"""Differentially verify state-2 counter updates away from its two effect thresholds."""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func80031FBCState2CounterPath"
START = 0x80031FBC
ENV = 0x81300000
ENV_SIZE = 0x60000
TABLE = 0x22AC
STRIDE = 0x1BB0
COUNT = 50
REPORT = ROOT / "build/research/environment-state2-counter-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(machine, start, slot, value, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0x5A000000 | (i << 12) | case) & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    body = bytearray([0xA5]) * ENV_SIZE
    for n in range(COUNT):
        off = TABLE + n * STRIDE
        body[off + 0x1BA4] = 0
        body[off + 0x1BAD] = (n * 37 + case) & 0xFF
    if slot is not None:
        off = TABLE + slot * STRIDE
        body[off + 0x1BA4] = 2
        body[off + 0x1BAD] = value
    cpu.mem_write(ENV, bytes(body))
    cpu.reg_write(UC_PPC_REG_3, ENV)
    cpu.ctl_flush_tb()
    cpu.emu_start(start, STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("execution did not return within instruction budget")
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
    thresholds = {0x13, 0x45}  # increment wraps to 0x14 or reaches 0x46
    boundary_values = [v for v in (0, 1, 2, 0x12, 0x14, 0x15, 0x44, 0x46,
                                    0x47, 0x7F, 0xFE, 0xFF) if v not in thresholds]
    for slot in range(COUNT):
        for value in boundary_values:
            cases.append((slot, value))
    for slot in (0, 24, 49):
        for value in range(256):
            if value not in thresholds:
                cases.append((slot, value))
    rng = random.Random(0x3211C)
    for _ in range(256):
        value = rng.randrange(256)
        while value in thresholds:
            value = rng.randrange(256)
        cases.append((rng.randrange(COUNT), value))
    for n, (slot, value) in enumerate(cases):
        expected = run(original, START, slot, value, n)
        actual = run(candidate, candidate.symbols[NAME], slot, value, n)
        if expected != actual:
            raise AssertionError(f"case {n}, slot {slot}, counter {value}: mismatch")
    source = ROOT / "research/environment_process_paths.cpp"
    link = ROOT / "research/environment_process_paths.ld"
    verifier = Path(__file__)
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "scope": "Full pristine-DOL func_80031FBC executions with one state-2 object and 49 state-0 objects. The state-2 counter's wrapped increment result is never 0x14 or 0x46, so the effect threshold paths are excluded. Compares the entire 0x60000-byte environment fixture, r14-r31, and stack pointer.",
        "excluded_preincrement_values": [0x13, 0x45],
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
