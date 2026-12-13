"""Differentially verify reverse lookup by value in the fixed 64-entry table."""
import hashlib
import json
import os
import struct
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS, TABLE = "func_800C4C84", 0x800C4C84, 0x80208E1C

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c4c84-global"), ("ZIG_LOCAL_CACHE_DIR", "c4c84-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C4C84_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C4C84.o", ROOT / "build/research/func_800C4C84.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C4C84.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def table_bytes(entries):
    rows = list(entries)[:64]
    rows.extend([(0x13572468, 0x24681357)] * (64 - len(rows)))
    return b"".join(struct.pack(">II", key & 0xFFFFFFFF, value & 0xFFFFFFFF) for key, value in rows)

def run(dol, elf, candidate, data, value):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    machine.cpu.mem_write(TABLE, data)
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, value & 0xFFFFFFFF)
    cpu.emu_start(machine.symbols[NAME], STOP, count=3000)
    return cpu.reg_read(UC_PPC_REG_3)

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    entries = [(0x10000 + i * 7, 0xA5000000 + i * 0x101) for i in range(64)]
    fixtures = [(entries, entries[i][1], entries[i][0]) for i in (0, 1, 16, 31, 62, 63)]
    dup = list(entries)
    dup[54] = (0xDEADBEEF, entries[16][1])
    fixtures.append((dup, entries[16][1], entries[16][0]))
    fixtures.extend([(entries, 0x7FFFFFFF, 0xFFFFFFFF),
                     (entries, 0xFFFFFFFF, 0xFFFFFFFF),
                     ([(0xFFFFFFFF, 0x80000000)], 0x80000000, 0xFFFFFFFF)])
    for rows, value, expected in fixtures:
        data = table_bytes(rows)
        original = run(dol, elf, False, data, value)
        candidate = run(dol, elf, True, data, value)
        expected &= 0xFFFFFFFF
        if original != candidate or candidate != expected:
            raise SystemExit(f"value={value:#x}: DOL={original:#x}, C={candidate:#x}, expected={expected:#x}")
    tracked = ["research/func_800C4C84_candidates.cpp", "research/func_800C4C84.ld", "tools/verify_func_800C4C84.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return values against the pristine DOL at first/middle/final indices, for misses, duplicate values and signed-boundary values in a controlled 64-entry table",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C4C84.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C4C84.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C4C84-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C cases for {NAME}")

if __name__ == "__main__":
    main()
