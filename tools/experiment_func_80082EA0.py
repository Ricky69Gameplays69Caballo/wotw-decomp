"""Test the in-place string reversal routine for length and alignment cases."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "func_80082EA0", 0x80082EA0, 0x81600000


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-82ea0-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-82ea0-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/f82ea0.o"
    elf = ROOT / "build/research/f82ea0.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-c", str(ROOT / "research/func_80082EA0_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/func_80082EA0_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, data, alignment):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    initial = b"\xB7" * alignment + data + b"\0" + b"\xE3" * 8
    machine.cpu.mem_write(BUFFER, initial)
    machine.call(NAME, BUFFER + alignment)
    return bytes(machine.cpu.mem_read(BUFFER, len(initial)))


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0x82EA0)
    cases = 0
    for alignment in range(4):
        for length in range(256):
            data = bytes(rng.randrange(1, 256) for _ in range(length))
            original = run(dol, elf, False, data, alignment)
            candidate = run(dol, elf, True, data, alignment)
            cases += 1
            if original != candidate:
                print(json.dumps({"status": "failed", "alignment": alignment,
                                  "length": length, "original": original.hex(),
                                  "candidate": candidate.hex()}))
                return

    tracked = [ROOT / "research/func_80082EA0_candidates.cpp",
               ROOT / "research/func_80082EA0_test.ld",
               ROOT / "tools/experiment_func_80082EA0.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": cases,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "full guarded buffer after reversing lengths 0..255 at all four byte alignments",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/f82ea0.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/f82ea0.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/func-80082EA0-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
