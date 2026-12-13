"""Differentially verify the game's table-based case-insensitive comparator."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "func_80082908", 0x80082908, 0x81600000


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-82908-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-82908-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/f82908.o"
    elf = ROOT / "build/research/f82908.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-fno-builtin", "-nostdlib", "-c", str(ROOT / "research/func_80082908_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/func_80082908_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, left, right):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    initial = bytearray(b"\xC7" * 256)
    left_addr, right_addr = BUFFER + 16, BUFFER + 128
    initial[16:16 + len(left) + 1] = left + b"\0"
    initial[128:128 + len(right) + 1] = right + b"\0"
    machine.cpu.mem_write(BUFFER, bytes(initial))
    return machine.call(NAME, left_addr, right_addr)


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0x82908)
    cases = []
    for left in (b"", b"a", b"ABC", b"Tom", b"hello world", b"Z9"):
        for right in (b"", b"A", b"abc", b"tom", b"HELLO WORLD", b"z9"):
            cases.append((left, right))
    alphabet = list(range(1, 256))
    for _ in range(1600):
        left = bytes(rng.choice(alphabet) for _ in range(rng.randrange(25)))
        right = bytes(rng.choice(alphabet) for _ in range(rng.randrange(25)))
        cases.append((left, right))

    for left, right in cases:
        original = run(dol, elf, False, left, right)
        candidate = run(dol, elf, True, left, right)
        if original != candidate:
            print(json.dumps({"status": "failed", "left": left.hex(),
                              "right": right.hex(), "original": original,
                              "candidate": candidate}))
            return

    tracked = [ROOT / "research/func_80082908_candidates.cpp",
               ROOT / "research/func_80082908_test.ld",
               ROOT / "tools/experiment_func_80082908.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": len(cases),
        "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "integer result for 1,636 explicit and deterministic random byte-string pairs, including high-byte values",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/f82908.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/f82908.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/func-80082908-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases),
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
