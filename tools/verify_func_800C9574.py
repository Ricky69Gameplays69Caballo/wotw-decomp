"""Differentially verify the three-argument front-end file-open wrapper."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STACK, STOP
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC,
)

NAME = "func_800C9574"
ADDRESS = 0x800C9574
HELPER = 0x800C78B8
SDA_BASE = 0x802613A0
ERROR = 0x80259F48
OUT = 0x81610000
REPORT = ROOT / "build/research/func-800c9574-verification.json"
SOURCE = ROOT / "research/func_800C9574_candidates.cpp"
LINKER_SCRIPT = ROOT / "research/func_800C9574_candidate.ld"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def invoke(machine, arguments, result, error):
    cpu = machine.cpu
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
    cpu.reg_write(UC_PPC_REG_3, OUT)
    cpu.reg_write(UC_PPC_REG_4, arguments[0])
    cpu.reg_write(UC_PPC_REG_5, arguments[1])
    cpu.reg_write(UC_PPC_REG_6, arguments[2])
    observed = []

    def helper_hook(uc, pc, size, user_data):
        observed.append((
            tuple(uc.reg_read(reg) for reg in
                  (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5)),
            int.from_bytes(uc.mem_read(ERROR, 4), "big"),
        ))
        uc.mem_write(ERROR, error.to_bytes(4, "big"))
        uc.reg_write(UC_PPC_REG_3, result)
        uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))

    hook = cpu.hook_add(UC_HOOK_CODE, helper_hook, begin=HELPER, end=HELPER)
    try:
        cpu.emu_start(machine.symbols[NAME], STOP, count=1000)
    finally:
        cpu.hook_del(hook)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise RuntimeError("wrapper failed to return")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_13) != SDA_BASE:
        raise AssertionError("stack or SDA was not preserved")
    if any(cpu.reg_read(UC_PPC_REG_0 + i) != 0 for i in range(14, 32)):
        raise AssertionError("callee-saved GPR changed")
    return (cpu.reg_read(UC_PPC_REG_3), observed,
            int.from_bytes(cpu.mem_read(ERROR, 4), "big"),
            bytes(cpu.mem_read(OUT, 4)))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    obj = ROOT / "build/research/func_800C9574_candidates.o"
    elf = ROOT / "build/research/func_800C9574_candidates.elf"
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "func-800c9574-zig-global"),
                         ("ZIG_LOCAL_CACHE_DIR", "func-800c9574-zig-local")):
        cache = ROOT / "build" / dirname
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-c", str(SOURCE), "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER_SCRIPT),
                    str(obj), "-o", str(elf)], cwd=ROOT, check=True)

    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, "gpr")}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf)
    rng = random.Random(0xC9574)
    cases = []
    for index in range(256):
        arguments = tuple(rng.getrandbits(32) for _ in range(3))
        result = (0xFFFFFFFF if index % 2 == 0 else
                  rng.choice((0, 1, 2, 0xFFFFFFFE, rng.getrandbits(32))))
        error = 0 if index % 3 == 0 else rng.getrandbits(32)
        initial_out = rng.getrandbits(32)
        for machine in (original, candidate):
            machine.cpu.mem_write(ERROR, rng.getrandbits(32).to_bytes(4, "big"))
            machine.cpu.mem_write(OUT, initial_out.to_bytes(4, "big"))
        observed_original = invoke(original, arguments, result, error)
        observed_candidate = invoke(candidate, arguments, result, error)
        expected_call = [(arguments, 0)]
        expected_out = error if result == 0xFFFFFFFF and error != 0 else initial_out
        if observed_original != observed_candidate:
            raise AssertionError(f"case {index}: DOL and candidate differ: "
                                 f"{observed_original!r} vs {observed_candidate!r}")
        returned, calls, final_error, out_bytes = observed_original
        if calls != expected_call or returned != result or final_error != error:
            raise AssertionError(f"case {index}: helper/result/error mismatch")
        if int.from_bytes(out_bytes, "big") != expected_out:
            raise AssertionError(f"case {index}: output {out_bytes.hex()} != {expected_out:#x}")
        cases.append({"case": index, "arguments": arguments, "helper_result": result,
                      "helper_error": error, "initial_output": initial_out,
                      "final_output": expected_out})

    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: ADDRESS},
        "elf_path": "build/research/func_800C9574_candidates.elf",
        "elf_sha256": sha(elf),
        "source_sha256": {path: sha(ROOT / path) for path in (
            "baserom.dol", "research/func_800C9574_candidates.cpp",
            "research/func_800C9574_candidate.ld", "tools/verify_func_800C9574.py")},
        "dependencies": ["func_800C78B8 at 0x800C78B8 (intercepted; DOL helper)"],
        "scope": "256 DOL comparisons cover three forwarded helper arguments, cleared-before-call error state, both -1 and non--1 results, zero/nonzero helper errors, return value, output word, stack/SDA and callee-saved GPRs.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases),
                      "function": NAME, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
