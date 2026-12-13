"""Verify the global music-engine runtime-state reset against the DOL."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STACK, STOP
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "func_800C191C"
ADDRESS = 0x800C191C
SDA = 0x802613A0
GLOBAL = 0x80204970
REPORT = ROOT / "build/research/func-800c191c-verification.json"
SOURCE = ROOT / "research/func_800C51CC_candidates.cpp"
LINKER = ROOT / "research/func_800C51CC_candidate.ld"
CLEARED = (0x04, 0x08, 0x0C, 0x10, 0x14, 0x18, 0x1C, 0x20, 0x24,
           0xA4, 0xAC, 0xB0, 0xB4, 0xB8, 0xCC, 0xD0, 0xD4, 0xD8,
           0xDC, 0xE0, 0xE4, 0xE8)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, initial, seed):
    cpu = machine.cpu
    cpu.mem_write(GLOBAL - 0x10, bytes([0xCC]) * 0x10 + initial)
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    for index in range(14, 32):
        cpu.reg_write(UC_PPC_REG_0 + index, (seed ^ index * 0x9E3779B9) & 0xFFFFFFFF)


def invoke(machine):
    cpu = machine.cpu
    cpu.emu_start(machine.symbols[NAME], STOP, count=1000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{NAME} stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_13) != SDA:
        raise AssertionError("stack or SDA was not preserved")
    saved = tuple(cpu.reg_read(UC_PPC_REG_0 + index) for index in range(14, 32))
    return bytes(cpu.mem_read(GLOBAL - 0x10, 0x110)), saved


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    obj = ROOT / "build/research/func_800C191C_verified.o"
    elf = ROOT / "build/research/func_800C191C_verified.elf"
    cache = ROOT / "build/func-800c191c-verifier-cache"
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
    rng = random.Random(0xC191C)
    cases = 512
    for case in range(cases):
        initial = bytes(rng.randrange(256) for _ in range(0x100))
        seed = rng.getrandbits(32)
        setup(original, initial, seed)
        observed_original = invoke(original)
        setup(candidate, initial, seed)
        observed_candidate = invoke(candidate)
        if observed_original != observed_candidate:
            raise AssertionError({"case": case, "original": observed_original,
                                  "candidate": observed_candidate})
        block = observed_original[0][0x10:0x110]
        for offset in CLEARED:
            if block[offset:offset + 4] != bytes(4):
                raise AssertionError({"case": case, "offset": hex(offset), "not_cleared": True})
        if block[0xEC:0xF0] != b"\xff\xff\xff\xff":
            raise AssertionError(f"case {case}: audio error sentinel is not -1")

    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "function": {"name": NAME, "address": ADDRESS, "size": 112},
        "candidate_symbol": NAME,
        "source_sha256": {
            "baserom.dol": sha(dol_path),
            "research/func_800C51CC_candidates.cpp": sha(SOURCE),
            "research/func_800C51CC_candidate.ld": sha(LINKER),
            "tools/verify_func_800C191C.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/func_800C191C_verified.elf",
        "elf_sha256": sha(elf), "compile_commands": [compile_command, link_command],
        "scope": (f"{cases} pristine-DOL whole-function comparisons over randomized "
                  "0x100-byte audio-state blocks; checks all cleared fields, the -1 error "
                  "sentinel, untouched neighboring bytes, stack/SDA and callee-saved GPRs."),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
