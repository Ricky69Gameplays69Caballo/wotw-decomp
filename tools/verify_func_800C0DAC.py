"""Verify the fixed-block copy wrapper's helper arguments and returned end pointer."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS, HELPER = "func_800C0DAC", 0x800C0DAC, 0x800C198C

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c0dac-global"), ("ZIG_LOCAL_CACHE_DIR", "c0dac-local")):
        p = ROOT / "build" / folder
        p.mkdir(parents=True, exist_ok=True)
        env[key] = str(p)
    src = ROOT / "research/func_800C0DAC_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C0DAC.o", ROOT / "build/research/func_800C0DAC.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C0DAC.ld"),
        "--gc-sections", "-u", NAME, "--defsym=func_800C198C=0x800C198C", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, destination, source):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    machine.cpu.mem_write(HELPER, bytes.fromhex("4e800020"))
    call_args = []
    def hook(uc, address, size, user):
        if address == HELPER:
            call_args.append(tuple(uc.reg_read(r) for r in (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5)))
    machine.cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        machine.cpu.reg_write(UC_PPC_REG_0 + i, 0)
    machine.cpu.reg_write(UC_PPC_REG_1, STACK)
    machine.cpu.reg_write(UC_PPC_REG_LR, STOP)
    machine.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    machine.cpu.reg_write(UC_PPC_REG_3, destination)
    machine.cpu.reg_write(UC_PPC_REG_4, source)
    machine.cpu.emu_start(machine.symbols[NAME], STOP, count=1000)
    return machine.cpu.reg_read(UC_PPC_REG_3), call_args

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    fixtures = [(0x81630000, 0x81640000), (0x81631234, 0x8164ABCD),
                (0x81700000, 0x815FFFF0), (0x80001000, 0x81FFFF00)]
    for destination, source in fixtures:
        original = run(dol, elf, False, destination, source)
        candidate = run(dol, elf, True, destination, source)
        if original != candidate:
            raise SystemExit(f"Mismatch dest={destination:#x}, source={source:#x}: {original} != {candidate}")
        expected = (destination + 0x100, [(source, destination, 0x100)])
        if candidate != expected:
            raise SystemExit(f"Unexpected helper contract: {candidate}, expected {expected}")
    tracked = ["research/func_800C0DAC_candidates.cpp", "research/func_800C0DAC.ld", "tools/verify_func_800C0DAC.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "returned end pointer and exact helper argument tuple for four destination/source pairs; helper body stubbed equally",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C0DAC.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C0DAC-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C cases for {NAME}")

if __name__ == "__main__":
    main()
