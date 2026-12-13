"""Verify the state-2 threshold-0x14 effect call arguments and object updates."""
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

NAME = "Func80031FBCState2Threshold20Path"
START = 0x80031FBC
CREATE_EFFECT = 0x8004DFCC
ENV = 0x81300000
ENV_SIZE = 0x60000
TABLE = 0x22AC
STRIDE = 0x1BB0
COUNT = 50
GAME = 0x81410000
SUBOBJECT = 0x81430000
EFFECT_CONTEXT = 0x81440000
GAME_GLOBAL = 0x801A5B44
REPORT = ROOT / "build/research/environment-state2-threshold20-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def install_effect_hook(machine, calls):
    def intercept(cpu, address, size, user_data):
        args = tuple(cpu.reg_read(UC_PPC_REG_3 + i) for i in range(8))
        scale = cpu.reg_read(UC_PPC_REG_FPR1)
        calls.append({"gpr": args, "fpr1": scale})
        cpu.reg_write(UC_PPC_REG_3, 0x13579BDF)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    machine.cpu.hook_add(UC_HOOK_CODE, intercept, begin=CREATE_EFFECT, end=CREATE_EFFECT)


def run(machine, start, slot, sub_mode, case, calls):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0x2D000000 | (i << 12) | case) & 0xFFFFFFFF)
    for i in range(25, 32):
        cpu.reg_write(UC_PPC_REG_FPR1 + i - 1, 0x3FF0000000000000 + i + case)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    body = bytearray([0x73]) * ENV_SIZE
    for n in range(COUNT):
        off = TABLE + n * STRIDE
        body[off + 0x1BA4] = 0
        body[off + 0x1BAD] = (case + n * 13) & 0xFF
    off = TABLE + slot * STRIDE
    body[off + 0x1BA4] = 2
    body[off + 0x1BAD] = 0x13
    body[off + 0x1B94:off + 0x1B98] = struct.pack(">I", SUBOBJECT)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(GAME + 0x2D888, struct.pack(">I", EFFECT_CONTEXT))
    cpu.mem_write(SUBOBJECT + 0x70, struct.pack(">I", sub_mode))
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
    original_calls, candidate_calls = [], []
    install_effect_hook(original, original_calls)
    install_effect_hook(candidate, candidate_calls)
    cases = [(slot, mode) for slot in range(COUNT) for mode in (0, 1, 2, 0xFFFFFFFF)]
    rng = random.Random(0x32134)
    cases.extend((rng.randrange(COUNT), rng.choice((0, 1, 2, 0xFFFFFFFF))) for _ in range(256))
    for n, (slot, sub_mode) in enumerate(cases):
        expected = run(original, START, slot, sub_mode, n, original_calls)
        actual = run(candidate, candidate.symbols[NAME], slot, sub_mode, n, candidate_calls)
        if expected != actual:
            raise AssertionError(f"case {n}, slot={slot}, sub_mode={sub_mode:#x}, calls={expected[-1]}/{actual[-1]}")
        if len(expected[-1]) != 1:
            raise AssertionError(f"case {n}: expected exactly one intercepted CreateEffect call")
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "scope": "Full pristine-DOL func_80031FBC executions with one state-2 object at counter 0x13, crossing to 0x14, and 49 inactive slots. Exercises zero, nonzero and randomized object+0x70 modes at every object slot. Captures and compares CreateEffect GPR arguments r3-r10 and f1, full environment memory, saved GPR/FPR state and stack pointer. CreateEffect internals are intercepted at entry and are outside this path claim.",
        "hooked_dependencies": [{"name": "CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv", "address": f"0x{CREATE_EFFECT:08X}", "treatment": "capture arguments, set deterministic return value, resume at LR"}],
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
