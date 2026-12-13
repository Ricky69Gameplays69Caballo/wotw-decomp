"""Differentially verify the paired frontend stream-setting wrappers."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, load_default_tools

FUNCTIONS = {"func_800C0D28": (0x800C0D28, "gpr"), "func_800C0D58": (0x800C0D58, "gpr")}
WRAPPER, STREAM = 0x81620000, 0x81621000

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c0d28-global"), ("ZIG_LOCAL_CACHE_DIR", "c0d28-local")):
        p = ROOT / "build" / folder
        p.mkdir(parents=True, exist_ok=True)
        env[key] = str(p)
    src = ROOT / "research/func_800C0D28_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C0D28.o", ROOT / "build/research/func_800C0D28.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C0D28.ld"),
        "--gc-sections", "-u", "func_800C0D28", "-u", "func_800C0D58",
        "--defsym=func_800CCDA0=0x800CCDA0", "--defsym=func_800CCDF4=0x800CCDF4", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, name, index, stream_ptr, initial):
    machine = PowerPCMachine(dol, FUNCTIONS, **({"elf": elf} if candidate else {}))
    machine.cpu.mem_write(WRAPPER, b"\0\0\0\0" + stream_ptr.to_bytes(4, "big") + b"\0" * 8)
    machine.cpu.mem_write(STREAM, initial)
    machine.call(name, WRAPPER, index)
    return bytes(machine.cpu.mem_read(STREAM, len(initial)))

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    cases = 0
    for name in FUNCTIONS:
        for index in [0, 1, 2, 0x7FFF, 0x8000, 0xFFFFFFFF]:
            for pointer in [0, STREAM]:
                initial = bytes((i * 37 + 11) & 255 for i in range(0x240))
                original = run(dol, elf, False, name, index, pointer, initial)
                candidate = run(dol, elf, True, name, index, pointer, initial)
                if original != candidate:
                    raise SystemExit(f"Mismatch {name}, index={index:#x}, stream={pointer:#x}")
                cases += 1
    src = "research/func_800C0D28_candidates.cpp"
    tracked = [src, "research/func_800C0D28.ld", "tools/verify_func_800C0D28.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": "frontend_stream_wrappers", "cases": cases,
        "calls_compared": {n: cases // 2 for n in FUNCTIONS}, "per_function_addresses": {n: a for n, (a, _) in FUNCTIONS.items()},
        "comparison": "complete 0x240-byte target state across null/non-null stream pointers and index boundary values",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C0D28.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    (ROOT / "build/research/frontend-stream-wrappers-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {cases} DOL-vs-C cases across both stream wrappers")

if __name__ == "__main__":
    main()
