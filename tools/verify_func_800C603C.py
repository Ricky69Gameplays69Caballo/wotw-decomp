"""Compare the vector quadrant classifier against the pristine DOL."""
import hashlib
import json
import os
import struct
import subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, INPUT = "func_800C603C", 0x800C603C, 0x816A0000

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c603c-global"), ("ZIG_LOCAL_CACHE_DIR", "c603c-local")):
        path = ROOT / "build" / folder; path.mkdir(parents=True, exist_ok=True); env[key] = str(path)
    src = ROOT / "research/func_800C603C_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C603C.o", ROOT / "build/research/func_800C603C.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-falign-functions=4", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-c", str(src), "-o", str(obj)],
        cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C603C.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, x_bits, z_bits):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    machine.cpu.mem_write(INPUT, struct.pack(">III", x_bits, 0x40000000, z_bits))
    return machine.call(NAME, INPUT)

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    vals = [0x00000000, 0x80000000, 0x00000001, 0x80000001, 0x3F800000, 0xBF800000,
            0x7F7FFFFF, 0xFF7FFFFF, 0x7F800000, 0xFF800000, 0x7FC00000, 0x7F800001]
    cases = [(x, z) for x in vals for z in vals]
    for x, z in cases:
        original, candidate = run(dol, elf, False, x, z), run(dol, elf, True, x, z)
        if original != candidate:
            raise SystemExit(f"mismatch x={x:#010x} z={z:#010x}: DOL={original}, C={candidate}")
    tracked = ["research/func_800C603C_candidates.cpp", "research/func_800C603C.ld",
               "tools/verify_func_800C603C.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(cases),
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "DOL and compiled C return values across all 144 X/Z combinations of signed zero, subnormal, finite extremes, infinities, quiet and signaling NaNs",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C603C.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C603C.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C603C-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(cases)} DOL-vs-C edge-value cases for {NAME}")

if __name__ == "__main__": main()
