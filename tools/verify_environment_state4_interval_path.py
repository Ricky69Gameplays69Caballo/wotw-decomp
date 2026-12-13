"""Verify state-4 interval timing inside the complete CEnvironment object loop."""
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

NAME, START = "Func80031FBCState4IntervalTransitionPath", 0x80031FBC
ENV, ENV_SIZE, TABLE, STRIDE, COUNT = 0x81300000, 0x60000, 0x22AC, 0x1BB0, 50
INTERVAL = 0x800FC960
REPORT = ROOT / "build/research/environment-state4-interval-path-verification.json"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def run(machine, entry, states, interval, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0x4A000000 | (i << 12) | seed) & 0xFFFFFFFF)
    for i in range(25, 32):
        cpu.reg_write(UC_PPC_REG_FPR1 + i - 1, 0x3FF0000000000000 + i + seed)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    rng = random.Random(seed)
    body = bytearray(rng.randbytes(ENV_SIZE))
    for n in range(COUNT):
        off = TABLE + n * STRIDE
        body[off + 0x1BA4] = 0
        body[off + 0x1BA0:off + 0x1BA4] = struct.pack(">I", rng.getrandbits(32))
    for slot, timer in states:
        off = TABLE + slot * STRIDE
        body[off + 0x1BA4] = 4
        body[off + 0x1BA0:off + 0x1BA4] = struct.pack(">I", timer)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(INTERVAL, struct.pack(">I", interval))
    cpu.reg_write(UC_PPC_REG_3, ENV)
    cpu.ctl_flush_tb()
    cpu.emu_start(entry, STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("state-4 loop exceeded instruction budget")
    return (bytes(cpu.mem_read(ENV, ENV_SIZE)),
            tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)),
            tuple(cpu.reg_read(UC_PPC_REG_FPR1 + i - 1) for i in range(25, 32)),
            cpu.reg_read(UC_PPC_REG_1))

def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n')
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "environment_state4_path")
    original = PowerPCMachine(dol, {"original": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    cases = []
    intervals = (0, 1, 2, 15, 0x100, 0xFFFFFFFE, 0xFFFFFFFF)
    for slot in range(COUNT):
        for interval in intervals:
            for timer in (0, max(0, interval - 1), interval, min(0xFFFFFFFF, interval + 1),
                          0xFFFFFFFE, 0xFFFFFFFF):
                cases.append(([(slot, timer)], interval))
    rng = random.Random(0x31FBC4)
    for _ in range(512):
        cases.append(([(rng.randrange(COUNT), rng.getrandbits(32))], rng.getrandbits(32)))
    for _ in range(64):
        slots = rng.sample(range(COUNT), 8)
        cases.append(([(slot, rng.getrandbits(32)) for slot in slots], rng.getrandbits(32)))
    for n, (states, interval) in enumerate(cases):
        seed = 0x4A000 + n
        expected = run(original, START, states, interval, seed)
        actual = run(candidate, candidate.symbols[NAME], states, interval, seed)
        if actual != expected:
            raise AssertionError(f"case {n}, states {states}, interval {interval:#x}: mismatch")
    source = ROOT / "research/environment_state4_path.cpp"
    link = ROOT / "research/environment_state4_path.ld"
    verifier = Path(__file__)
    report = {"status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
              "scope": "Full pristine-DOL func_80031FBC loop executions with state-4 objects, neighboring state-0 objects, intervals including wrap boundaries, and multi-object sets; compares complete 0x60000-byte environment fixture, r14-r31, f25-f31, and stack.",
              "candidate_symbol": NAME,
              "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                                str(source.relative_to(ROOT)): sha(source),
                                str(link.relative_to(ROOT)): sha(link),
                                str(verifier.relative_to(ROOT)): sha(verifier)},
              "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": sha(elf),
              "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))

if __name__ == "__main__":
    main()
