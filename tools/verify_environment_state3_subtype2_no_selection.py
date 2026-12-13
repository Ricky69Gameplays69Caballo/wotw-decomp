"""Verify the no-selected-player fallback for state-3 subtype 2."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func80031FBCState3Subtype2NoSelectionPath"
START = 0x80031FBC
ENV = 0x81300000
ENV_SIZE = 0x60000
TABLE = 0x22AC
STRIDE = 0x1BB0
COUNT = 50
INTERVAL = 0x800FC960
GAME = 0x81410000
GAME_GLOBAL = 0x801A5B44
SUBOBJECT = 0x81430000
REPORT = ROOT / "build/research/environment-state3-subtype2-no-selection-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(machine, start, slot, owner, timer, interval, float_bits, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0x2F000000 | (i << 12) | case) & 0xFFFFFFFF)
    for i in range(25, 32):
        cpu.reg_write(UC_PPC_REG_FPR1 + i - 1, 0x3FF0000000000000 + i + case)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    body = bytearray([0x55]) * ENV_SIZE
    for n in range(COUNT):
        off = TABLE + n * STRIDE
        body[off + 0x1BA4] = 0
    off = TABLE + slot * STRIDE
    body[off + 0x1BA4] = 3
    body[off + 0x1BA7] = 2
    body[off + 0x1B94:off + 0x1B98] = struct.pack(">I", SUBOBJECT)
    body[off + 0x1BA0:off + 0x1BA4] = struct.pack(">I", timer)
    body[off + 0x1B7C:off + 0x1B80] = struct.pack(">I", float_bits)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(GAME + 0x2D874, b"\x01")
    cpu.mem_write(GAME + 0x520 + 0xB388, b"\x00\x00\x00\x00")
    cpu.mem_write(GAME + 0x520 + 0xB38C, b"\x00\x00\x00\x00")
    cpu.mem_write(SUBOBJECT + 0x7B, bytes([owner]))
    cpu.mem_write(INTERVAL, struct.pack(">I", interval))
    cpu.reg_write(UC_PPC_REG_3, ENV)
    if start != START:
        cpu.reg_write(UC_PPC_REG_4, slot)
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
        for owner, timer, interval in ((0, 0, 1), (7, 9, 1), (8, 9, 1),
                                       (255, 10, 1), (7, 0xFFFFFFFF, 0),
                                       (8, 0xFFFFFFFF, 0xFFFFFFFF)):
            cases.append((slot, owner, timer, interval, 0x3F800000))
    for slot in (0, 24, 49):
        for owner in (7, 8, 0, 255):
            for interval in (0, 1, 2, 10, 0x10000000, 0xFFFFFFFF):
                for timer in (0, 1, 9, 10, 11, 0xFFFFFFFE, 0xFFFFFFFF):
                    cases.append((slot, owner, timer, interval, 0x41200000))
    rng = random.Random(0x3256C)
    floats = (0, 0x80000000, 0x3F800000, 0xBF800000,
              0x41200000, 0xC1200000, 0x7F7FFFFF, 0xFF7FFFFF)
    for _ in range(256):
        cases.append((rng.randrange(COUNT), rng.choice((0, 7, 8, 255)),
                      rng.randrange(0x100000000), rng.randrange(0x100000000),
                      rng.choice(floats)))
    for n, args in enumerate(cases):
        expected = run(original, START, *args, n)
        actual = run(candidate, candidate.symbols[NAME], *args, n)
        if expected != actual:
            raise AssertionError(f"case {n}, args={args}")
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "scope": "Full pristine-DOL func_80031FBC executions with one scan entry with an incomplete player pointer pair, one state-3/subtype-2 object and 49 inactive slots. Owner type 8 takes the wait path; other owner values advance the timer and float and test wrapped 10*interval transition to state 9. Compares full environment memory, r14-r31, f25-f31 and r1.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/environment_process_paths.cpp": sha(ROOT / "research/environment_process_paths.cpp"),
                          "research/environment_process_paths.ld": sha(ROOT / "research/environment_process_paths.ld"),
                          str(Path(__file__).relative_to(ROOT)): sha(Path(__file__))},
        "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": sha(elf),
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()

