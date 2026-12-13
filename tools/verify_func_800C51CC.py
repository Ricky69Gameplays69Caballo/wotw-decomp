"""Verify the DSP voice-record reset routine against the pristine DOL."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STACK, STOP
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_13, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "func_800C51CC"
ADDRESS = 0x800C51CC
SDA = 0x802613A0
VOICE = 0x81300000
REPORT = ROOT / "build/research/func-800c51cc-verification.json"
SOURCE = ROOT / "research/func_800C51CC_candidates.cpp"
LINKER = ROOT / "research/func_800C51CC_candidate.ld"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, data, preserve, seed):
    cpu = machine.cpu
    cpu.mem_write(VOICE, data)
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_3, VOICE)
    cpu.reg_write(UC_PPC_REG_4, preserve)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    for index in range(14, 32):
        cpu.reg_write(UC_PPC_REG_0 + index, (seed ^ (index * 0x10204081)) & 0xFFFFFFFF)


def invoke(machine):
    cpu = machine.cpu
    cpu.emu_start(machine.symbols[NAME], STOP, count=10000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{NAME} stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_13) != SDA:
        raise AssertionError("stack or SDA was not preserved")
    saved = tuple(cpu.reg_read(UC_PPC_REG_0 + index) for index in range(14, 32))
    return bytes(cpu.mem_read(VOICE, 0x100)), saved


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    obj = ROOT / "build/research/func_800C51CC_verified.o"
    elf = ROOT / "build/research/func_800C51CC_verified.elf"
    cache = ROOT / "build/func-800c51cc-verifier-cache"
    (cache / "global").mkdir(parents=True, exist_ok=True)
    (cache / "local").mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["ZIG_GLOBAL_CACHE_DIR"] = str(cache / "global")
    env["ZIG_LOCAL_CACHE_DIR"] = str(cache / "local")
    compile_command = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                       "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
                       "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
                       "-nostdlib", "-I", str(ROOT / "include"), "-I", str(ROOT), "-c",
                       str(SOURCE), "-o", str(obj)]
    link_command = [str(linker), "-m", "elf32ppc", "-T", str(LINKER), str(obj), "-o", str(elf)]
    subprocess.run(compile_command, cwd=ROOT, env=env, check=True)
    subprocess.run(link_command, cwd=ROOT, check=True)
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {NAME: (ADDRESS, None)})
    candidate = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf)
    rng = random.Random(0xC51CC)
    flags = list(range(256)) + [rng.getrandbits(32) for _ in range(256)]
    for case, preserve in enumerate(flags):
        seed = rng.getrandbits(32)
        initial = bytes(rng.randrange(256) for _ in range(0x100))
        setup(original, initial, preserve, seed)
        state_original, regs_original = invoke(original)
        setup(candidate, initial, preserve, seed)
        state_candidate, regs_candidate = invoke(candidate)
        if state_original != state_candidate or regs_original != regs_candidate:
            differing = next((i for i, (a, b) in enumerate(zip(state_original, state_candidate))
                              if a != b), None)
            raise AssertionError({"case": case, "preserve": preserve,
                                  "first_memory_difference": differing,
                                  "saved_registers_match": regs_original == regs_candidate})
        if state_original[0:4] != bytes(4) or state_original[0x84:0x88] != bytes(4):
            raise AssertionError(f"case {case}: voice handles not cleared")
        if preserve == 0 and state_original[0x88:0x8C] != bytes(4):
            raise AssertionError(f"case {case}: history pointer not cleared")
        if preserve != 0 and state_original[0x88:0x8C] != initial[0x88:0x8C]:
            raise AssertionError(f"case {case}: history pointer not preserved")

    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "calls_compared": {NAME: len(flags)},
        "per_function_addresses": {NAME: ADDRESS},
        "function": {"name": NAME, "address": ADDRESS, "size": 152},
        "candidate_symbol": NAME,
        "source_sha256": {
            "baserom.dol": sha(dol_path),
            "research/func_800C51CC_candidates.cpp": sha(SOURCE),
            "research/func_800C51CC_candidate.ld": sha(LINKER),
            "tools/verify_func_800C51CC.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/func_800C51CC_verified.elf",
        "elf_sha256": sha(elf), "compile_commands": [compile_command, link_command],
        "scope": (f"{len(flags)} pristine-DOL whole-function comparisons; exhausts "
                  "all byte-sized preserve values and adds 256 randomized 32-bit values, "
                  "with randomized 0x100-byte voice records. Compares the complete voice "
                  "record and all callee-saved GPRs, and checks stack/SDA plus the conditional "
                  "history-pointer rule. The original DOL memset helper executes unchanged."),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(flags),
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
