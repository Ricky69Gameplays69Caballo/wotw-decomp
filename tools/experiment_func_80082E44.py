"""Differentially check the bounded character-field increment routine."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "func_80082E44", 0x80082E44, 0x81600000


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-82e44-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-82e44-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/f82e44.o"
    elf = ROOT / "build/research/f82e44.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-c", str(ROOT / "research/func_80082E44_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/func_80082E44_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, data, index):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    initial = b"\xA7" * 8 + data + b"\0" + b"\xD5" * 8
    machine.cpu.mem_write(BUFFER, initial)
    result = machine.call(NAME, BUFFER + 8, index)
    return result, bytes(machine.cpu.mem_read(BUFFER, len(initial)))


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0x82E44)
    cases = 0
    values = [ord(c) for c in "0123456789/49/99/59/00/" ] + [0, 0xFF, 0x80]
    for index in range(0, 17):
        for terminal in values:
            data = bytearray(rng.randrange(0x30, 0x3A) for _ in range(16))
            data[max(0, index - 1)] = terminal
            original = run(dol, elf, False, bytes(data), index)
            candidate = run(dol, elf, True, bytes(data), index)
            cases += 1
            if original != candidate:
                print(json.dumps({"status": "failed", "index": index,
                                  "data": bytes(data).hex(),
                                  "original": [original[0], original[1].hex()],
                                  "candidate": [candidate[0], candidate[1].hex()]}))
                return

    tracked = [ROOT / "research/func_80082E44_candidates.cpp",
               ROOT / "research/func_80082E44_test.ld",
               ROOT / "tools/experiment_func_80082E44.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": cases,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return value and guarded buffer across indices 0..16, decimal carry patterns, and signed/unsigned boundary bytes",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/f82e44.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/f82e44.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/func-80082E44-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
