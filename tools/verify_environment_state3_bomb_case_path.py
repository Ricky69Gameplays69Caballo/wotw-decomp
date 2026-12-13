"""Verify state-3 subtype-0 bomb classification and timer setup in the original loop."""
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

NAME = "Func80031FBCState3BombCasePath"
START = 0x80031FBC
CLASSIFIER = 0x80031F18
ENV = 0x81300000
ENV_SIZE = 0x60000
TABLE = 0x22AC
STRIDE = 0x1BB0
COUNT = 50
INTERVAL = 0x800FC960
GAME = 0x81410000
MATCH = 0x81420000
META = 0x81430000
GAME_GLOBAL = 0x801A5B44
REPORT = ROOT / "build/research/environment-state3-bomb-case-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(machine, start, slot, arena, subtype, interval, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0x2B000000 | (i << 12) | case) & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    body = bytearray([0x5A]) * ENV_SIZE
    for n in range(COUNT):
        off = TABLE + n * STRIDE
        body[off + 0x1BA4] = 0
        body[off + 0x1BA0:off + 0x1BA4] = struct.pack(">I", 0x10000 + n + case)
    off = TABLE + slot * STRIDE
    body[off + 0x1BA4] = 3
    body[off + 0x1BA7] = 0
    body[off + 0x1BA0:off + 0x1BA4] = struct.pack(">I", 0xABC00000 | case)
    body[off + 0x1B94:off + 0x1B98] = struct.pack(">I", META)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(GAME + 0x518, struct.pack(">I", MATCH))
    cpu.mem_write(MATCH + 0x5BD, bytes([arena]))
    cpu.mem_write(META + 0x85, bytes([subtype]))
    cpu.mem_write(INTERVAL, struct.pack(">I", interval))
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
    subtypes = (0, 2, 3, 6, 255)
    for arena in range(256):
        for subtype in subtypes:
            cases.append((arena % COUNT, arena, subtype, (arena * 0x10203) & 0xFFFFFFFF))
    for slot in range(COUNT):
        cases.append((slot, (slot * 17) & 0xFF, (slot * 29) & 0xFF,
                      (0xFFFFFFFF - slot * 0x12345) & 0xFFFFFFFF))
    rng = random.Random(0x32354)
    for _ in range(256):
        cases.append((rng.randrange(COUNT), rng.randrange(256), rng.randrange(256),
                      rng.randrange(0x100000000)))
    for n, (slot, arena, subtype, interval) in enumerate(cases):
        expected = run(original, START, slot, arena, subtype, interval, n)
        actual = run(candidate, candidate.symbols[NAME], slot, arena, subtype, interval, n)
        if expected != actual:
            raise AssertionError(f"case {n}, slot={slot}, arena={arena}, subtype={subtype}")
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "scope": "Full pristine-DOL func_80031FBC executions for one state-3/subtype-0 object plus 49 inactive slots. Exercises all arena byte values with subtype IDs 0, 2, 3, 6 and 255, plus randomized and slot coverage. The original IsObjectABomb__12CEnvironmentP6OBJECT helper at 0x80031F18 is called as a dependency; its full routine is independently reconstructed/verified. Compares complete environment fixture, r14-r31 and r1.",
        "dependencies": [{"name": "IsObjectABomb__12CEnvironmentP6OBJECT", "address": f"0x{CLASSIFIER:08X}", "treatment": "pristine-DOL call; separately reconstructed and verified in the player suite"}],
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
