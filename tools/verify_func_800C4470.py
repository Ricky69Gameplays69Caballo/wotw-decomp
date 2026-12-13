"""Verify null-safe resource release behavior against the DOL."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_LR, UC_PPC_REG_MSR)

NAME, ADDRESS, RELEASE = "func_800C4470", 0x800C4470, 0x800CCB28
OBJECT, RESOURCE = 0x81630000, 0x81631000

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c4470-global"), ("ZIG_LOCAL_CACHE_DIR", "c4470-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C4470_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C4470.o", ROOT / "build/research/func_800C4470.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C4470.ld"),
        "--gc-sections", "-u", NAME, f"--defsym=func_800CCB28={RELEASE:#x}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, object_pointer, resource_value):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    cpu = machine.cpu
    cpu.mem_write(RELEASE, bytes.fromhex("4e800020"))
    cpu.mem_write(OBJECT, bytes(0x20))
    cpu.mem_write(OBJECT + 4, (resource_value & 0xFFFFFFFF).to_bytes(4, "big"))
    calls = []
    def hook(uc, pc, size, user):
        if pc == RELEASE:
            calls.append((uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4)))
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, object_pointer)
    cpu.emu_start(machine.symbols[NAME], STOP, count=1000)
    return calls

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    fixtures = [(0, 0), (OBJECT, 0), (OBJECT, RESOURCE), (OBJECT, 0xFFFFFFFF)]
    for obj, resource in fixtures:
        original = run(dol, elf, False, obj, resource)
        candidate = run(dol, elf, True, obj, resource)
        expected = [(resource, 1)] if obj and resource else []
        if original != candidate or candidate != expected:
            raise SystemExit(f"object={obj:#x} resource={resource:#x}: DOL={original}, C={candidate}, expected={expected}")
    tracked = ["research/func_800C4470_candidates.cpp", "research/func_800C4470.ld", "tools/verify_func_800C4470.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "release call count and receiver/mode arguments across null object, null resource, and valid/edge resource pointers",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C4470.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C4470.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C4470-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C cleanup cases for {NAME}")

if __name__ == "__main__":
    main()
