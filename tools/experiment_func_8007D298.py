"""Differentially check the recovered audio initialization helper."""
import hashlib
import itertools
import json
import os
import subprocess
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
                               UC_PPC_REG_LR, UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_8007D298", 0x8007D298
GLOBAL, CALLBACK = 0x801E4B20, 0x810F0000
DEPENDENCIES = (0x8008A9B4, 0x80080824, 0x80080D8C)


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-7d298-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-7d298-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/f7d298.o"
    elf = ROOT / "build/research/f7d298.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-c", str(ROOT / "research/func_8007D298_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/func_8007D298_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, args, callback_result, final_state):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    initial = bytearray(0x800)
    initial[0x698:0x69C] = CALLBACK.to_bytes(4, "big")
    initial[0x6CC:0x6D0] = final_state.to_bytes(4, "big")
    machine.cpu.mem_write(GLOBAL, bytes(initial))
    machine.cpu.mem_write(CALLBACK, b"\x4e\x80\x00\x20")
    for address in DEPENDENCIES:
        machine.cpu.mem_write(address, b"\x4e\x80\x00\x20")

    calls = []

    def hook(cpu, pc, _size, _data):
        if pc == CALLBACK or pc in DEPENDENCIES:
            calls.append((pc, cpu.reg_read(UC_PPC_REG_LR),
                          cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                          cpu.reg_read(UC_PPC_REG_5)))
        if pc == CALLBACK:
            cpu.reg_write(UC_PPC_REG_3, callback_result)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        elif pc in DEPENDENCIES:
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    machine.cpu.hook_add(UC_HOOK_CODE, hook)
    result = machine.call(NAME, *args)
    return result, bytes(machine.cpu.mem_read(GLOBAL, len(initial))), calls


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    cases = 0
    for args, callback_result, final_state in itertools.product(
            ((0, 0), (1, 2), (0x1234, 0x2345)), (0, 1, 0x12345678), (0, 1, 4, 5)):
        original = run(dol, elf, False, args, callback_result, final_state)
        candidate = run(dol, elf, True, args, callback_result, final_state)
        left = (original[0], original[1], [(c[0], c[2:]) for c in original[2]])
        right = (candidate[0], candidate[1], [(c[0], c[2:]) for c in candidate[2]])
        cases += 1
        if left != right:
            print(json.dumps({"status": "failed", "args": args,
                "callback_result": callback_result, "final_state": final_state,
                "original_calls": original[2], "candidate_calls": candidate[2]}))
            return

    tracked = [ROOT / "research/func_8007D298_candidates.cpp",
               ROOT / "research/func_8007D298_test.ld",
               ROOT / "tools/experiment_func_8007D298.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": cases,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return value, 0x800-byte audio state, callback arguments, and dependency order/arguments",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/f7d298.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/f7d298.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/func-8007D298-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
