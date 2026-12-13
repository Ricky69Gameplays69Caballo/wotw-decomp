"""Verify the integer-to-string formatter against the retail DOL."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "func_80082EEC", 0x80082EEC, 0x81600000


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-82eec-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-82eec-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/f82eec.o"
    elf = ROOT / "build/research/f82eec.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-fno-builtin", "-nostdlib", "-c", str(ROOT / "research/func_80082EEC_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/func_80082EEC_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, value, base):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    initial = b"\x96" * 16 + b"\xA5" * 64 + b"\x69" * 16
    machine.cpu.mem_write(BUFFER, initial)
    result = machine.call(NAME, value, BUFFER + 16, base)
    return result, bytes(machine.cpu.mem_read(BUFFER, len(initial)))


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0x82EEC)
    values = [0, 1, 9, 10, 35, 36, 99, 100, 0x3FFFFFFF,
              0x40000000, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF]
    values += [rng.getrandbits(32) for _ in range(100)]
    cases = 0
    for base in range(2, 37):
        for value in values:
            original = run(dol, elf, False, value, base)
            candidate = run(dol, elf, True, value, base)
            cases += 1
            if original != candidate:
                print(json.dumps({"status": "failed", "base": base, "value": value,
                    "original_return": original[0], "candidate_return": candidate[0],
                    "original_buffer": original[1].hex(),
                    "candidate_buffer": candidate[1].hex()}))
                return

    tracked = [ROOT / "research/func_80082EEC_candidates.cpp",
               ROOT / "research/func_80082EEC_test.ld",
               ROOT / "tools/experiment_func_80082EEC.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": cases,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return buffer pointer and guarded output for bases 2..36, signed edge cases, and 100 deterministic random 32-bit values",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/f82eec.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/f82eec.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/func-80082EEC-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
