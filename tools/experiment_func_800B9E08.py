"""Compare the indexed diagnostic-message wrapper's OSReport arguments."""
import hashlib
import json
import os
import subprocess
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_LR, UC_PPC_REG_PC
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, REPORT = "func_800B9E08", 0x800B9E08, 0x8008A9B4


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-b9e08-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-b9e08-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/fb9e08.o"
    elf = ROOT / "build/research/fb9e08.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-c", str(ROOT / "research/func_800B9E08_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/func_800B9E08_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, index):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    calls = []

    def hook(cpu, pc, _size, _data):
        if pc == REPORT:
            calls.append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                          cpu.reg_read(UC_PPC_REG_5)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    machine.cpu.hook_add(UC_HOOK_CODE, hook)
    machine.call(NAME, index)
    return calls


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    for index in range(256):
        original, candidate = run(dol, elf, False, index), run(dol, elf, True, index)
        if original != candidate:
            print(json.dumps({"status": "failed", "index": index,
                              "original": original, "candidate": candidate}))
            return

    tracked = [ROOT / "research/func_800B9E08_candidates.cpp",
               ROOT / "research/func_800B9E08_test.ld",
               ROOT / "tools/experiment_func_800B9E08.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": 256,
        "calls_compared": {NAME: 256},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "OSReport format pointer and both indexed table values for indices 0..255",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/fb9e08.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/fb9e08.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/func-800B9E08-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": 256,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
