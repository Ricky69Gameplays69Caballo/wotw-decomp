"""Verify teardown of the two active music DSP voices against the DOL."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STACK, STOP
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_13, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "func_800C1840"
HELPER = "func_800C51CC"
ADDRESS = 0x800C1840
HELPER_ADDRESS = 0x800C51CC
SDA = 0x802613A0
GLOBAL = 0x80204970
VOICE0 = 0x81300000
VOICE1 = 0x81301000
REPORT = ROOT / "build/research/func-800c1840-verification.json"
SOURCE = ROOT / "research/func_800C51CC_candidates.cpp"
LINKER = ROOT / "research/func_800C51CC_candidate.ld"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, seed):
    cpu = machine.cpu
    rng = random.Random(seed)
    cpu.mem_write(GLOBAL, bytes(rng.randrange(256) for _ in range(0x100)))
    cpu.mem_write(VOICE0, bytes(rng.randrange(256) for _ in range(0x100)))
    cpu.mem_write(VOICE1, bytes(rng.randrange(256) for _ in range(0x100)))
    cpu.mem_write(GLOBAL + 4, bytes((1, 2, 3, 4)))
    cpu.mem_write(GLOBAL + 0xB4, VOICE0.to_bytes(4, "big"))
    cpu.mem_write(GLOBAL + 0xB8, VOICE1.to_bytes(4, "big"))
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    for index in range(14, 32):
        cpu.reg_write(UC_PPC_REG_0 + index, (seed ^ index * 0x01020305) & 0xFFFFFFFF)


def invoke(machine, candidate):
    cpu = machine.cpu
    helper_address = machine.elf_symbols[HELPER] if candidate else HELPER_ADDRESS
    calls = []

    def hook(uc, address, size, user_data):
        calls.append((uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4),
                      int.from_bytes(uc.mem_read(GLOBAL + 0xB4, 4), "big"),
                      int.from_bytes(uc.mem_read(GLOBAL + 0xB8, 4), "big")))

    handle = cpu.hook_add(UC_HOOK_CODE, hook, begin=helper_address, end=helper_address)
    try:
        cpu.emu_start(machine.symbols[NAME], STOP, count=10000)
    finally:
        cpu.hook_del(handle)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{NAME} stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_13) != SDA:
        raise AssertionError("stack or SDA was not preserved")
    saved = tuple(cpu.reg_read(UC_PPC_REG_0 + index) for index in range(14, 32))
    audio = bytes(cpu.mem_read(GLOBAL, 0x100))
    voices = (bytes(cpu.mem_read(VOICE0, 0x100)), bytes(cpu.mem_read(VOICE1, 0x100)))
    return calls, audio, voices, saved


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    obj = ROOT / "build/research/func_800C1840_verified.o"
    elf = ROOT / "build/research/func_800C1840_verified.elf"
    cache = ROOT / "build/func-800c1840-verifier-cache"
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
    functions = {NAME: (ADDRESS, None), HELPER: (HELPER_ADDRESS, None)}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf)
    rng = random.Random(0xC1840)
    cases = 256
    for case in range(cases):
        seed = rng.getrandbits(32)
        setup(original, seed)
        observed_original = invoke(original, False)
        setup(candidate, seed)
        observed_candidate = invoke(candidate, True)
        if observed_original != observed_candidate:
            raise AssertionError({"case": case, "original": observed_original,
                                  "candidate": observed_candidate})
        expected_calls = [(VOICE0, 1, VOICE0, VOICE1),
                          (VOICE1, 1, 0, VOICE1)]
        if observed_original[0] != expected_calls:
            raise AssertionError({"case": case, "helper_call_trace": observed_original[0]})
        if int.from_bytes(observed_original[1][4:8], "big") != 0:
            raise AssertionError("audio running flag was not cleared")
        if int.from_bytes(observed_original[1][0xB4:0xB8], "big") != 0 or \
                int.from_bytes(observed_original[1][0xB8:0xBC], "big") != 0:
            raise AssertionError("voice pointers were not cleared")

    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "function": {"name": NAME, "address": ADDRESS, "size": 84},
        "candidate_symbol": NAME,
        "dependencies": [HELPER],
        "source_sha256": {
            "baserom.dol": sha(dol_path),
            "research/func_800C51CC_candidates.cpp": sha(SOURCE),
            "research/func_800C51CC_candidate.ld": sha(LINKER),
            "tools/verify_func_800C1840.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/func_800C1840_verified.elf",
        "elf_sha256": sha(elf), "compile_commands": [compile_command, link_command],
        "scope": (f"{cases} pristine-DOL whole-function comparisons with randomized "
                  "audio globals and two complete voice records. Compares helper call "
                  "order/arguments and pointer state at each call, final audio globals, "
                  "both voice records, all callee-saved GPRs and stack/SDA. Candidate "
                  "calls the separately verified readable voice-reset implementation; "
                  "original execution calls the unchanged DOL helper."),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
