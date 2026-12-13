"""Test the recovered table-driven string conversion against the retail DOL."""
import hashlib
import json
import os
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_80082E00", 0x80082E00
BUFFER = 0x81600000


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-82e00-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-82e00-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/f82e00.o"
    elf = ROOT / "build/research/f82e00.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-c", str(ROOT / "research/func_80082E00_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/func_80082E00_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, value):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    payload = value if isinstance(value, bytes) else bytes((value,))
    initial = b"\xA5" + payload + b"\0" + b"\x5A" * 16
    machine.cpu.mem_write(BUFFER, initial)
    machine.call(NAME, BUFFER + 1)
    return bytes(machine.cpu.mem_read(BUFFER, len(initial)))


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    count = 0
    values = [0] + list(range(1, 256)) + [
        bytes((1, 2)), bytes((0x41, 0x61)), bytes(range(1, 256)),
        bytes((0x7F, 0x80, 0xFF, 0x61)),
    ]
    for value in values:
        original = run(dol, elf, False, value)
        candidate = run(dol, elf, True, value)
        count += 1
        if original != candidate:
            print(json.dumps({"status": "failed", "input_byte": value,
                              "original": original.hex(), "candidate": candidate.hex()}))
            return

    tracked = [ROOT / "research/func_80082E00_candidates.cpp",
               ROOT / "research/func_80082E00_test.ld",
               ROOT / "tools/experiment_func_80082E00.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": count,
        "calls_compared": {NAME: count},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "full guarded string buffer for all 256 possible initial byte values, empty input, and four multi-byte strings including all nonzero byte values",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/f82e00.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/f82e00.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/func-80082E00-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": count,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()
