"""Differentially verify the fixed-capacity key/value lookup routine."""
import hashlib
import json
import os
import struct
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS, TABLE = "func_800C4CBC", 0x800C4CBC, 0x80208E1C

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c4cbc-global"), ("ZIG_LOCAL_CACHE_DIR", "c4cbc-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C4CBC_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C4CBC.o", ROOT / "build/research/func_800C4CBC.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C4CBC.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def make_table(entries):
    rows = list(entries)[:64]
    rows.extend([(0x13572468, 0x24681357)] * (64 - len(rows)))
    return b"".join(struct.pack(">II", key & 0xFFFFFFFF, value & 0xFFFFFFFF) for key, value in rows)

def run(dol, elf, candidate, table_data, key):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    machine.cpu.mem_write(TABLE, table_data)
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, key & 0xFFFFFFFF)
    cpu.emu_start(machine.symbols[NAME], STOP, count=3000)
    return cpu.reg_read(UC_PPC_REG_3)

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    all_entries = [(i * 0x10201, 0xA5000000 + i) for i in range(64)]
    fixtures = []
    for index in (0, 1, 17, 31, 62, 63):
        fixtures.append((all_entries, all_entries[index][0], all_entries[index][1]))
    duplicate = list(all_entries)
    duplicate[45] = (all_entries[17][0], 0xDEADBEEF)
    fixtures.append((duplicate, all_entries[17][0], all_entries[17][1]))
    fixtures.extend([
        (all_entries, 0x7FFFFFFF, 0xFFFFFFFF),
        (all_entries, 0xFFFFFFFF, 0xFFFFFFFF),
        ([(0xFFFFFFFF, 0x80000000)], 0xFFFFFFFF, 0x80000000),
    ])
    for entries, key, expected in fixtures:
        table_data = make_table(entries)
        original = run(dol, elf, False, table_data, key)
        candidate = run(dol, elf, True, table_data, key)
        expected &= 0xFFFFFFFF
        if original != candidate or candidate != expected:
            raise SystemExit(f"key={key:#x}: DOL={original:#x}, C={candidate:#x}, expected={expected:#x}")
    tracked = ["research/func_800C4CBC_candidates.cpp", "research/func_800C4CBC.ld", "tools/verify_func_800C4CBC.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return values against the original DOL for first/middle/final slots, miss, duplicate key, and signed-boundary keys in a controlled 64-entry table",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C4CBC.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C4CBC.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C4CBC-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C cases for {NAME}")

if __name__ == "__main__":
    main()
