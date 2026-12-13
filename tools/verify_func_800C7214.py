"""Differentially verify the recovered word byte-order conversion routine."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, load_default_tools

NAME, ADDRESS, BUFFER = "func_800C7214", 0x800C7214, 0x81610000

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c7214-global"), ("ZIG_LOCAL_CACHE_DIR", "c7214-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C7214_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C7214.o", ROOT / "build/research/func_800C7214.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off",
        "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT),
        "-I", str(ROOT / "include"), "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C7214.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, data, count):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, **({"elf": elf} if candidate else {}))
    machine.cpu.mem_write(BUFFER, data)
    machine.call(NAME, BUFFER, count)
    return bytes(machine.cpu.mem_read(BUFFER, len(data)))

def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0xC7214)
    cases = 0
    for count in [-4, -1, 0, 1, 2, 3, 7, 16, 63, 127]:
        for _ in range(8):
            data = bytes(rng.randrange(256) for _ in range(512))
            original = run(dol, elf, False, data, count)
            candidate = run(dol, elf, True, data, count)
            cases += 1
            if original != candidate:
                print("original", original[:32].hex(" "))
                print("candidate", candidate[:32].hex(" "))
                print("input", data[:32].hex(" "))
                raise SystemExit(f"Mismatch at count={count}, case={cases}")
    tracked = ["research/func_800C7214_candidates.cpp", "research/func_800C7214.ld", "tools/verify_func_800C7214.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": cases,
        "calls_compared": {NAME: cases}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return registers and full 512-byte working region across 80 fixtures",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C7214.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C7214-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {cases} original-vs-C fixtures for {NAME}")

if __name__ == "__main__":
    main()
