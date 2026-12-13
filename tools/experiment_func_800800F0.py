"""Differentially verify the timer accumulator update helper."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_800800F0", 0x800800F0
COUNTER = 0x801ED390
STATE_RANGES = ((0x801ED388, 16), (0x80183CF0, 4))


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-800f0-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-800f0-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/f800f0.o"
    elf = ROOT / "build/research/f800f0.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-c", str(ROOT / "research/func_800800F0_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/func_800800F0_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, initial_counter):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    machine.cpu.mem_write(COUNTER - 8, b"\xA5" * 16)
    machine.cpu.mem_write(0x80183CF0, b"\x5A" * 4)
    machine.cpu.mem_write(COUNTER, initial_counter.to_bytes(4, "big"))
    machine.call(NAME)
    return tuple(bytes(machine.cpu.mem_read(start, size)) for start, size in STATE_RANGES)


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0x800800F0)
    values = [0, 1, 0x3FF, 0x400, 0x1FBFF, 0x1FC00, 0x1FC01,
              0x20000, 0xFFFFFFFF] + [rng.getrandbits(32) for _ in range(64)]
    for value in values:
        original = run(dol, elf, False, value)
        candidate = run(dol, elf, True, value)
        if original != candidate:
            print(json.dumps({"status": "failed", "counter": value,
                              "original": [x.hex() for x in original],
                              "candidate": [x.hex() for x in candidate]}))
            return

    tracked = [ROOT / "research/func_800800F0_candidates.cpp",
               ROOT / "research/func_800800F0_test.ld",
               ROOT / "tools/experiment_func_800800F0.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": len(values),
        "calls_compared": {NAME: len(values)},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "all four affected global words for threshold boundaries and 64 deterministic random 32-bit accumulator values",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/f800f0.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/f800f0.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/func-800800F0-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(values),
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
