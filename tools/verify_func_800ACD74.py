"""Verify the initializer's vtable write and forwarded base-setup call."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_LR, UC_PPC_REG_MSR)

NAME, ADDRESS, BASE_SETUP = "func_800ACD74", 0x800ACD74, 0x800ACD40
OBJECT = 0x81630000

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "acd74-global"), ("ZIG_LOCAL_CACHE_DIR", "acd74-local")):
        p = ROOT / "build" / folder
        p.mkdir(parents=True, exist_ok=True)
        env[key] = str(p)
    src = ROOT / "research/func_800ACD74_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800ACD74.o", ROOT / "build/research/func_800ACD74.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800ACD74.ld"),
        "--gc-sections", "-u", NAME, f"--defsym=func_800ACD40={BASE_SETUP:#x}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, flags):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    machine.cpu.mem_write(BASE_SETUP, bytes.fromhex("4e800020"))
    machine.cpu.mem_write(OBJECT, bytes(0x40))
    forwarded = []
    def hook(uc, address, size, user):
        if address == BASE_SETUP:
            forwarded.append((uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4)))
    machine.cpu.hook_add(UC_HOOK_CODE, hook)
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, OBJECT)
    cpu.reg_write(UC_PPC_REG_4, flags)
    cpu.emu_start(machine.symbols[NAME], STOP, count=1000)
    vtable = int.from_bytes(cpu.mem_read(OBJECT, 4), "big")
    return vtable, forwarded

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    fixtures = [0, 1, 2, 3, 0xFFFFFFFF]
    for flags in fixtures:
        original, candidate = run(dol, elf, False, flags), run(dol, elf, True, flags)
        expected = (0x80191AD8, [(OBJECT, flags)])
        if original != candidate or candidate != expected:
            raise SystemExit(f"flags={flags:#x}: DOL={original}, C={candidate}, expected={expected}")
    tracked = ["research/func_800ACD74_candidates.cpp", "research/func_800ACD74.ld", "tools/verify_func_800ACD74.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "first-stage vtable contents and exact base-setup receiver/flags across five flag values; base setup sink stubbed identically",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800ACD74.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800ACD74-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C cases for {NAME}")

if __name__ == "__main__":
    main()
