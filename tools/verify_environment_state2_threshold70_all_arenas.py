"""Verify all state-2 counter-0x46 arena effect branches and argument sets."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func80031FBCState2Threshold70AllArenasPath"
START = 0x80031FBC
CREATE_EFFECT = 0x8004DFCC
ENV = 0x81300000
ENV_SIZE = 0x60000
TABLE = 0x22AC
STRIDE = 0x1BB0
COUNT = 50
GAME = 0x81410000
MATCH = 0x81420000
SUBOBJECT = 0x81430000
EFFECT_CONTEXT = 0x81440000
GAME_GLOBAL = 0x801A5B44
REPORT = ROOT / "build/research/environment-state2-threshold70-all-arenas-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def install_hook(machine, calls):
    def intercept(cpu, address, size, user_data):
        calls.append({"gpr": tuple(cpu.reg_read(UC_PPC_REG_3 + i) for i in range(8)),
                      "fpr1": cpu.reg_read(UC_PPC_REG_FPR1)})
        cpu.reg_write(UC_PPC_REG_3, 0x2468ACE0)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    machine.cpu.hook_add(UC_HOOK_CODE, intercept, begin=CREATE_EFFECT, end=CREATE_EFFECT)


def run(machine, start, slot, arena, subtype, case, calls):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0x2E000000 | (i << 12) | case) & 0xFFFFFFFF)
    for i in range(25, 32):
        cpu.reg_write(UC_PPC_REG_FPR1 + i - 1, 0x3FF0000000000000 + i + case)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    body = bytearray([0x6E]) * ENV_SIZE
    for n in range(COUNT):
        off = TABLE + n * STRIDE
        body[off + 0x1BA4] = 0
    off = TABLE + slot * STRIDE
    body[off + 0x1BA4] = 2
    body[off + 0x1BAD] = 0x45
    body[off + 0x1B94:off + 0x1B98] = struct.pack(">I", SUBOBJECT)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(GAME + 0x518, struct.pack(">I", MATCH))
    cpu.mem_write(GAME + 0x2D888, struct.pack(">I", EFFECT_CONTEXT))
    cpu.mem_write(MATCH + 0x5BD, bytes([arena]))
    cpu.mem_write(SUBOBJECT + 0x85, bytes([subtype]))
    cpu.reg_write(UC_PPC_REG_3, ENV)
    calls.clear()
    cpu.ctl_flush_tb()
    cpu.emu_start(start, STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("execution did not return within instruction budget")
    return (bytes(cpu.mem_read(ENV, ENV_SIZE)),
            tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)),
            tuple(cpu.reg_read(UC_PPC_REG_FPR1 + i - 1) for i in range(25, 32)),
            cpu.reg_read(UC_PPC_REG_1), list(calls))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n')
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "environment_process_paths")
    original = PowerPCMachine(dol, {"original": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    orig_calls, cand_calls = [], []
    install_hook(original, orig_calls)
    install_hook(candidate, cand_calls)
    cases = []
    for arena in range(256):
        for subtype in (0, 6, 7, 8):
            cases.append((arena % COUNT, arena, subtype))
    cases.extend((slot, slot % 256, (slot * 17) & 0xFF) for slot in range(COUNT))
    rng = random.Random(0x321AC70)
    cases.extend((rng.randrange(COUNT), rng.randrange(256), rng.randrange(256)) for _ in range(256))
    for n, (slot, arena, subtype) in enumerate(cases):
        expected = run(original, START, slot, arena, subtype, n, orig_calls)
        actual = run(candidate, candidate.symbols[NAME], slot, arena, subtype, n, cand_calls)
        if expected != actual:
            raise AssertionError(f"case {n}, slot={slot}, arena={arena}, subtype={subtype}, calls={expected[-1]}/{actual[-1]}")
        expected_count = int((arena, subtype) in ((0, 7), (8, 6), (1, 8)))
        if len(expected[-1]) != expected_count:
            raise AssertionError(f"case {n}: expected {expected_count} intercepted effects")
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "scope": "Full pristine-DOL func_80031FBC executions with one state-2 object at preincrement counter 0x45, crossing to 0x46, and 49 inactive slots. Covers all 256 arena IDs, all 50 object positions, subtype IDs 0/6/7/8 and randomized combinations. Captures CreateEffect r3-r10 and f1, compares full environment, saved GPR/FPR state and stack. Effect service internals are intercepted and outside this path claim.",
        "arena_dispatch": {"arena_0_subtype_7": 0x30, "arena_8_subtype_6": 0x32, "arena_1_subtype_8": 0x34},
        "hooked_dependencies": [{"name": "CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv", "address": f"0x{CREATE_EFFECT:08X}", "treatment": "capture arguments, return deterministic value, resume at LR"}],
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
