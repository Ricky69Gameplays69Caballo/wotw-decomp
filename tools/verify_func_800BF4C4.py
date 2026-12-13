"""Differentially verify the two-message diagnostic wrapper."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS, PRINTF = "func_800BF4C4", 0x800BF4C4, 0x8008254C
SECOND_FORMAT, POINTER = 0x800F8ABC, 0x81630000

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "bf4c4-global"), ("ZIG_LOCAL_CACHE_DIR", "bf4c4-local")):
        p = ROOT / "build" / folder
        p.mkdir(parents=True, exist_ok=True)
        env[key] = str(p)
    src = ROOT / "research/func_800BF4C4_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800BF4C4.o", ROOT / "build/research/func_800BF4C4.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800BF4C4.ld"),
        "--gc-sections", "-u", NAME, f"--defsym=func_8008254C={PRINTF:#x}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, first_format):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    machine.cpu.mem_write(PRINTF, bytes.fromhex("4e800020"))
    seen = []
    def hook(uc, address, size, user):
        if address == PRINTF:
            seen.append((uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4)))
    machine.cpu.hook_add(UC_HOOK_CODE, hook)
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, first_format)
    cpu.reg_write(UC_PPC_REG_4, 0x13579BDF)
    cpu.emu_start(machine.symbols[NAME], STOP, count=1000)
    return seen

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    fixtures = [0x800F8ABC, 0x800F8A00, 0x81630000, 0x12345678, 0xFFFFFFFF]
    for first_format in fixtures:
        original = run(dol, elf, False, first_format)
        candidate = run(dol, elf, True, first_format)
        expected = [(first_format, 0x13579BDF), (SECOND_FORMAT, 0x13579BDF)]
        if original != candidate or candidate != expected:
            raise SystemExit(f"format={first_format:#x}: DOL={original}, C={candidate}, expected={expected}")
    tracked = ["research/func_800BF4C4_candidates.cpp", "research/func_800BF4C4.ld", "tools/verify_func_800BF4C4.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "both ordered format-pointer and preserved r4 values captured at each logging call across five first-message values",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800BF4C4.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800BF4C4-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C cases for {NAME}")

if __name__ == "__main__":
    main()
