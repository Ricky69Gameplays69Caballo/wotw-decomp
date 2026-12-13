"""Differentially verify concatenation and its return pointer."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "strcat", 0x8008299C, 0x81600000


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-strcat-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-strcat-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/strcat.o"
    elf = ROOT / "build/research/strcat.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-fno-builtin", "-nostdlib", "-c", str(ROOT / "research/strcat_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/strcat_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, first, second, dest_align, src_align):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    initial = bytearray(b"\xD2" * 640)
    dest = BUFFER + 32 + dest_align
    src = BUFFER + 320 + src_align
    initial[32 + dest_align:32 + dest_align + len(first) + 1] = first + b"\0"
    initial[320 + src_align:320 + src_align + len(second) + 1] = second + b"\0"
    machine.cpu.mem_write(BUFFER, bytes(initial))
    result = machine.call(NAME, dest, src)
    return result, bytes(machine.cpu.mem_read(BUFFER, len(initial)))


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0x8299C)
    cases = 0
    for dest_align in range(4):
        for src_align in range(4):
            for first_len in range(17):
                for second_len in (0, 1, 7, 15, 31):
                    first = bytes(rng.randrange(1, 256) for _ in range(first_len))
                    second = bytes(rng.randrange(1, 256) for _ in range(second_len))
                    original = run(dol, elf, False, first, second, dest_align, src_align)
                    candidate = run(dol, elf, True, first, second, dest_align, src_align)
                    cases += 1
                    if original != candidate:
                        print(json.dumps({"status": "failed", "dest_align": dest_align,
                            "src_align": src_align, "first_len": first_len,
                            "second_len": second_len, "original_return": original[0],
                            "candidate_return": candidate[0],
                            "original": original[1].hex(), "candidate": candidate[1].hex()}))
                        return

    tracked = [ROOT / "research/strcat_candidates.cpp", ROOT / "research/strcat_test.ld",
               ROOT / "tools/experiment_strcat.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": cases,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return destination and full memory region across 16 source/destination alignments and multiple empty/nonempty string lengths",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/strcat.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/strcat.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/strcat-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
