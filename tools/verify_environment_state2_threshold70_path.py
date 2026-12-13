"""Verify the state-2 0x46 counter transition for arenas without special effects."""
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

NAME = "Func80031FBCState2Threshold70Path"
START = 0x80031FBC
ENV = 0x81300000
ENV_SIZE = 0x60000
TABLE = 0x22AC
STRIDE = 0x1BB0
COUNT = 50
GAME = 0x81410000
MATCH = 0x81420000
GAME_GLOBAL = 0x801A5B44
REPORT = ROOT / "build/research/environment-state2-threshold70-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(machine, start, slot, arena, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0x2C000000 | (i << 12) | case) & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    body = bytearray([0x6D]) * ENV_SIZE
    for n in range(COUNT):
        off = TABLE + n * STRIDE
        body[off + 0x1BA4] = 0
    off = TABLE + slot * STRIDE
    body[off + 0x1BA4] = 2
    body[off + 0x1BAD] = 0x45
    body[off + 0x1BA0:off + 0x1BA4] = struct.pack(">I", case * 17)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(GAME + 0x518, struct.pack(">I", MATCH))
    cpu.mem_write(MATCH + 0x5BD, bytes([arena]))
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
    cases = [(arena % COUNT, arena) for arena in range(256) if arena not in (0, 1, 8)]
    cases.extend((slot, 2) for slot in range(COUNT))
    rng = random.Random(0x321AC)
    cases.extend((rng.randrange(COUNT), rng.choice([a for a in range(256) if a not in (0, 1, 8)]))
                 for _ in range(128))
    for n, (slot, arena) in enumerate(cases):
        expected = run(original, START, slot, arena, n)
        actual = run(candidate, candidate.symbols[NAME], slot, arena, n)
        if expected != actual:
            raise AssertionError(f"case {n}, slot={slot}, arena={arena}")
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "scope": "Full pristine-DOL func_80031FBC executions with one state-2 object at preincrement counter 0x45, so the byte reaches 0x46, and 49 inactive slots. Exercises all arenas except 0, 1 and 8, whose effect branches are excluded, across all object slot positions. Compares the full environment fixture, r14-r31 and stack pointer.",
        "excluded_arena_ids": [0, 1, 8],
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
