"""Differentially check the string-copy implementation over alignments."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "strcpy", 0x80082AD4, 0x81600000


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-strcpy-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-strcpy-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/strcpy.o"
    elf = ROOT / "build/research/strcpy.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-fno-builtin", "-nostdlib", "-c", str(ROOT / "research/strcpy_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/strcpy_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, source_data, source_align, dest_align):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    initial = bytearray(b"\xCD" * 640)
    dest = BUFFER + 32 + dest_align
    src = BUFFER + 320 + source_align
    initial[32 + dest_align:32 + dest_align + 160] = b"\xA5" * 160
    initial[320 + source_align:320 + source_align + len(source_data) + 1] = source_data + b"\0"
    machine.cpu.mem_write(BUFFER, bytes(initial))
    result = machine.call(NAME, dest, src)
    return result, bytes(machine.cpu.mem_read(BUFFER, len(initial)))


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0x82AD4)
    cases = 0
    for source_align in range(4):
        for dest_align in range(4):
            for length in range(81):
                data = bytes(rng.randrange(1, 256) for _ in range(length))
                original = run(dol, elf, False, data, source_align, dest_align)
                candidate = run(dol, elf, True, data, source_align, dest_align)
                cases += 1
                if original != candidate:
                    print(json.dumps({"status": "failed", "source_align": source_align,
                        "dest_align": dest_align, "length": length,
                        "original_return": original[0], "candidate_return": candidate[0],
                        "original": original[1].hex(), "candidate": candidate[1].hex()}))
                    return

    tracked = [ROOT / "research/strcpy_candidates.cpp", ROOT / "research/strcpy_test.ld",
               ROOT / "tools/experiment_strcpy.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": cases,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return destination and full memory region across 16 source/destination alignments and lengths 0..80",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/strcpy.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/strcpy.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/strcpy-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
