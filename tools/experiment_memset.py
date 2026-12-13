"""Verify the reconstructed memset implementation against the retail DOL."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "memset", 0x80082874, 0x81600000


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-memset-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-memset-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/memset.o"
    elf = ROOT / "build/research/memset.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-fno-builtin", "-nostdlib", "-c", str(ROOT / "research/memset_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/memset_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, alignment, count, value, initial):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    machine.cpu.mem_write(BUFFER, initial)
    result = machine.call(NAME, BUFFER + alignment, value, count)
    return result, bytes(machine.cpu.mem_read(BUFFER, len(initial)))


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0x82874)
    cases = 0
    for alignment in range(4):
        for count in list(range(33)) + [47, 63, 64, 65, 127, 255]:
            for value in (0, 1, 0x80, 0xFF, 0x1FF):
                initial = bytes(rng.randrange(256) for _ in range(320))
                original = run(dol, elf, False, alignment, count, value, initial)
                candidate = run(dol, elf, True, alignment, count, value, initial)
                cases += 1
                if original != candidate:
                    print(json.dumps({"status": "failed", "alignment": alignment,
                        "count": count, "value": value,
                        "original_return": original[0], "candidate_return": candidate[0],
                        "original": original[1].hex(), "candidate": candidate[1].hex()}))
                    return

    tracked = [ROOT / "research/memset_candidates.cpp",
               ROOT / "research/memset_test.ld", ROOT / "tools/experiment_memset.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": cases,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return pointer and entire guarded memory block across four alignments, 0..32 and long counts, and five byte values",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/memset.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/memset.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/memset-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
