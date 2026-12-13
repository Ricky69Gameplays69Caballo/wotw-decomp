"""Verify the reconstructed memcpy implementation against the retail DOL."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "memcpy", 0x800827D0, 0x81600000


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-memcpy-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-memcpy-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/memcpy.o"
    elf = ROOT / "build/research/memcpy.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-fno-builtin", "-nostdlib", "-c", str(ROOT / "research/memcpy_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/memcpy_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, data, source_align, dest_align):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    initial = bytes((i * 73 + 19) & 0xFF for i in range(2048))
    source = BUFFER + 1024 + source_align
    destination = BUFFER + 32 + dest_align
    block = bytearray(initial)
    block[1024 + source_align:1024 + source_align + len(data)] = data
    machine.cpu.mem_write(BUFFER, bytes(block))
    result = machine.call(NAME, destination, source, len(data))
    return result, bytes(machine.cpu.mem_read(BUFFER, len(block)))


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0x827D0)
    cases = 0
    lengths = list(range(65)) + [79, 127, 128, 129, 255, 511]
    for source_align in range(4):
        for dest_align in range(4):
            for length in lengths:
                data = bytes(rng.randrange(256) for _ in range(length))
                original = run(dol, elf, False, data, source_align, dest_align)
                candidate = run(dol, elf, True, data, source_align, dest_align)
                cases += 1
                if original != candidate:
                    print(json.dumps({"status": "failed", "source_align": source_align,
                        "dest_align": dest_align, "length": length,
                        "original_return": original[0], "candidate_return": candidate[0],
                        "original": original[1].hex(), "candidate": candidate[1].hex()}))
                    return

    tracked = [ROOT / "research/memcpy_candidates.cpp", ROOT / "research/memcpy_test.ld",
               ROOT / "tools/experiment_memcpy.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": cases,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return pointer and full memory for 16 alignments and lengths 0..64 plus long block sizes",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/memcpy.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/memcpy.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/memcpy-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
