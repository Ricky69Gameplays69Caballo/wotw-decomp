"""Differentially verify the record-existence wrapper against the DOL."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS = "func_800BE468", 0x800BE468
QUERY_PTR = 0x81630000

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "be468-global"), ("ZIG_LOCAL_CACHE_DIR", "be468-local")):
        p = ROOT / "build" / folder
        p.mkdir(parents=True, exist_ok=True)
        env[key] = str(p)
    src = ROOT / "research/func_800BE468_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800BE468.o", ROOT / "build/research/func_800BE468.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800BE468.ld"),
        "--gc-sections", "-u", NAME, "--defsym=func_800BF4F8=0x800BF4F8", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, query, value=None):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    if value is not None:
        machine.cpu.mem_write(query, value.to_bytes(4, "big"))
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, query & 0xFFFFFFFF)
    cpu.emu_start(machine.symbols[NAME], STOP, count=10000)
    return cpu.reg_read(UC_PPC_REG_3)

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    fixtures = [(0, None), (-1, None), (QUERY_PTR, 0), (QUERY_PTR, 1),
                (QUERY_PTR, 0xFFFFFFFF), (QUERY_PTR, 0x12345678)]
    for query, value in fixtures:
        original = run(dol, elf, False, query, value)
        candidate = run(dol, elf, True, query, value)
        if original != candidate:
            raise SystemExit(f"query={query:#x}, value={value}: DOL={original}, C={candidate}")
        expected = 1 if query == -1 or (query not in (0,) and value not in (None, 0)) else 0
        if candidate != expected:
            raise SystemExit(f"unexpected normalized result for query={query:#x}, value={value}: {candidate}")
    tracked = ["research/func_800BE468_candidates.cpp", "research/func_800BE468.ld", "tools/verify_func_800BE468.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "normalized boolean across null, -1 sentinel, null/nonzero pointed records and mixed pointer values; accessor runs from pristine DOL",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800BE468.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800BE468-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C cases for {NAME}")

if __name__ == "__main__":
    main()
