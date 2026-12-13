"""Differentially verify the pending-mode transition gate."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS, FLAG, TRANSITION = "func_800C2310", 0x800C2310, 0x80259770, 0x800C2A64
SDA_BASE = 0x802613A0

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c2310-global"), ("ZIG_LOCAL_CACHE_DIR", "c2310-local")):
        p = ROOT / "build" / folder
        p.mkdir(parents=True, exist_ok=True)
        env[key] = str(p)
    src = ROOT / "research/func_800C2310_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C2310.o", ROOT / "build/research/func_800C2310.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C2310.ld"),
        "--gc-sections", "-u", NAME, f"--defsym=func_800C2A64={TRANSITION:#x}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, initial):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None)
    machine.cpu.mem_write(TRANSITION, bytes.fromhex("4e800020"))
    machine.cpu.mem_write(FLAG, initial.to_bytes(4, "big"))
    calls = []
    machine.cpu.hook_add(UC_HOOK_CODE,
        lambda uc, address, size, user: calls.append(address) if address == TRANSITION else None)
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.emu_start(machine.symbols[NAME], STOP, count=1000)
    return calls

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    fixtures = [0, 1, 2, 0x7FFFFFFF, 0xFFFFFFFF]
    for value in fixtures:
        original, candidate = run(dol, elf, False, value), run(dol, elf, True, value)
        if original != candidate:
            raise SystemExit(f"Pending flag {value:#x}: DOL calls={original}, C calls={candidate}")
        expected = [] if value == 0 else [TRANSITION]
        if candidate != expected:
            raise SystemExit(f"Unexpected call result for {value:#x}: {candidate}")
    tracked = ["research/func_800C2310_candidates.cpp", "research/func_800C2310.ld", "tools/verify_func_800C2310.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "transition-helper call trace for clear, set, mixed-bit and signed/unsigned boundary flag values; helper sink stubbed identically",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C2310.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C2310-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C cases for {NAME}")

if __name__ == "__main__":
    main()
