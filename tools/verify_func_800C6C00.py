"""Compare streaming descriptor reset with the pristine DOL."""
import hashlib
import json
import os
import struct
import subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_800C6C00", 0x800C6C00
CASES = [(0x816A0000, 0x35), (0x816A0100, 0xA7), (0x81700000, 0xC3), (0x81800020, 0x5E)]

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c6c00-global"), ("ZIG_LOCAL_CACHE_DIR", "c6c00-local")):
        p = ROOT / "build" / folder; p.mkdir(parents=True, exist_ok=True); env[key] = str(p)
    src = ROOT / "research/func_800C6C00_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C6C00.o", ROOT / "build/research/func_800C6C00.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C6C00.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True); return elf

def execute(dol, elf, candidate, pointer, seed):
    m = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None, use_original_symbols=candidate)
    original = bytes((i * 67 + seed) & 0xFF for i in range(0xF0))
    m.cpu.mem_write(pointer, original); m.call(NAME, pointer)
    return bytes(m.cpu.mem_read(pointer, 0xF0))

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    for pointer, seed in CASES:
        original = execute(dol, elf, False, pointer, seed); candidate = execute(dol, elf, True, pointer, seed)
        if original != candidate: raise SystemExit(f"pointer={pointer:#x}, seed={seed:#x}: changed bytes differ at {[i for i,(a,b) in enumerate(zip(original,candidate)) if a!=b]}")
    tracked = ["research/func_800C6C00_candidates.cpp", "research/func_800C6C00.ld", "tools/verify_func_800C6C00.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(CASES),
        "calls_compared": {NAME: len(CASES)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "full 0xF0 descriptor post-state compared for four address/seed fixtures; untouched bytes are checked as well as the 21 cleared words",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C6C00.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C6C00.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C6C00-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(CASES)} full-state comparisons for {NAME}")

if __name__ == "__main__": main()
