"""Compare audio-mode dispatch, return values and calls with the original."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_PC
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_80080620", 0x80080620
MODE, VALUE = 0x80183CF0, 0x801ED398
DEPENDENCIES = (0x80080548, 0x8008031C)


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-80620-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-80620-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/f80620.o"
    elf = ROOT / "build/research/f80620.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-c", str(ROOT / "research/func_80080620_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/func_80080620_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, mode, value):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    machine.cpu.mem_write(MODE, mode.to_bytes(4, "big"))
    machine.cpu.mem_write(VALUE, value.to_bytes(4, "big"))
    calls = []

    def hook(cpu, pc, _size, _data):
        if pc in DEPENDENCIES:
            calls.append(pc)
            cpu.reg_write(UC_PPC_REG_3, 0x1234)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    machine.cpu.hook_add(UC_HOOK_CODE, hook)
    return machine.call(NAME), calls


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0x80620)
    modes = list(range(8)) + [0xFFFFFFFF] + [rng.getrandbits(32) for _ in range(16)]
    values = [0, 1, 0x12345678, 0xFFFFFFFF]
    cases = 0
    for mode in modes:
        for value in values:
            original, candidate = run(dol, elf, False, mode, value), run(dol, elf, True, mode, value)
            cases += 1
            if original != candidate:
                print(json.dumps({"status": "failed", "mode": mode, "value": value,
                                  "original": original, "candidate": candidate}))
                return

    tracked = [ROOT / "research/func_80080620_candidates.cpp",
               ROOT / "research/func_80080620_test.ld",
               ROOT / "tools/experiment_func_80080620.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": cases,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return values and exact dispatch target for modes 0..7, all-ones, and 16 deterministic random modes over four result values",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/f80620.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/f80620.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/func-80080620-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
