"""Compare reconstructed 64-record mode count against original DOL execution."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, load_default_tools

NAME, ADDRESS, TABLE = "func_800C5354", 0x800C5354, 0x80208D1C

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c5354-global"), ("ZIG_LOCAL_CACHE_DIR", "c5354-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C5354_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C5354.o", ROOT / "build/research/func_800C5354.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C5354.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, values):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, **({"elf": elf} if candidate else {}))
    machine.cpu.mem_write(TABLE, b"".join(v.to_bytes(4, "big") for v in values))
    return machine.call(NAME)

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    rng = random.Random(0xC5354)
    fixtures = [[0] * 64, [2] * 64, [1] * 64, [2 if i % 2 else 0 for i in range(64)]]
    fixtures.extend([[rng.choice([0, 1, 2, 3, 0xFFFFFFFF]) for _ in range(64)] for _ in range(96)])
    for i, values in enumerate(fixtures):
        original, candidate = run(dol, elf, False, values), run(dol, elf, True, values)
        if original != candidate:
            raise SystemExit(f"Mismatch fixture {i}: DOL={original}, C={candidate}")
    tracked = ["research/func_800C5354_candidates.cpp", "research/func_800C5354.ld", "tools/verify_func_800C5354.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "returned count across zero, all-match, no-match, alternating and randomized 64-record tables",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C5354.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C5354-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C fixtures for {NAME}")

if __name__ == "__main__":
    main()
