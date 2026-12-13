"""Differentially test the game's active data-span bounds checker."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STOP, STACK, load_default_tools
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR
from unicorn import UC_HOOK_CODE

NAME, ADDRESS, DATA_START = "func_800C0DE8", 0x800C0DE8, 0x81630000
DATA_END = DATA_START + 0x98000
SDA_BASE = 0x802613A0
LOGGER = 0x8008254C

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c0de8-global"), ("ZIG_LOCAL_CACHE_DIR", "c0de8-local")):
        p = ROOT / "build" / folder
        p.mkdir(parents=True, exist_ok=True)
        env[key] = str(p)
    src = ROOT / "research/func_800C0DE8_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C0DE8.o", ROOT / "build/research/func_800C0DE8.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C0DE8.ld"),
        "--gc-sections", "-u", NAME, "--defsym=func_8008254C=0x8008254C", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, pointer, size):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, **({"elf": elf} if candidate else {}))
    # Isolate the diagnostic side effect while preserving the original branch
    # and return path: both executions call a one-instruction log sink.
    machine.cpu.mem_write(LOGGER, bytes.fromhex("4e800020"))
    machine.cpu.mem_write(0x80259734, DATA_START.to_bytes(4, "big"))
    for i in range(32):
        machine.cpu.reg_write(UC_PPC_REG_0 + i, 0)
    machine.cpu.reg_write(UC_PPC_REG_1, STACK)
    machine.cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
    machine.cpu.reg_write(UC_PPC_REG_LR, STOP)
    machine.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    machine.cpu.reg_write(UC_PPC_REG_3, pointer)
    machine.cpu.reg_write(UC_PPC_REG_4, size)
    log_arguments = []
    machine.cpu.hook_add(UC_HOOK_CODE, lambda uc, address, size, user: log_arguments.append(uc.reg_read(UC_PPC_REG_3)) if address == LOGGER else None)
    machine.cpu.emu_start(machine.symbols[NAME], STOP, count=2000)
    return machine.cpu.reg_read(UC_PPC_REG_3), log_arguments

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    fixtures = [(DATA_START, 0), (DATA_START, 1), (DATA_START + 4, 4),
        (DATA_END - 4, 4), (DATA_END, 0), (DATA_END, 1),
        (DATA_START - 1, 0), (DATA_END + 1, 0), (DATA_START - 4, 5),
        (0xFFFFFFFF, 2), (0xFFFFFFFF, 0), (DATA_START + 0x1234, 0x100)]
    for pointer, size in fixtures:
        expected = run(dol, elf, False, pointer, size)
        actual = run(dol, elf, True, pointer, size)
        if expected != actual:
            raise SystemExit(f"Mismatch span=({pointer:#x}, {size:#x}): DOL={expected}, C={actual}")
    tracked = ["research/func_800C0DE8_candidates.cpp", "research/func_800C0DE8.ld", "tools/verify_func_800C0DE8.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "DOL/C return values and exact diagnostic format pointer for inclusive boundaries, out-of-range spans and 32-bit wrap; logger body stubbed equally",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C0DE8.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C0DE8-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C boundary cases for {NAME}")

if __name__ == "__main__":
    main()
