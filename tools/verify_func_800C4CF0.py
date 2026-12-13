"""Differentially verify key removal, slot clearing and the missing-key log path."""
import hashlib
import json
import os
import struct
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_LR, UC_PPC_REG_MSR)

NAME, ADDRESS, TABLE, LOGGER = "func_800C4CF0", 0x800C4CF0, 0x80208E1C, 0x800C03A8
LOG_FORMAT = 0x800F9828

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c4cf0-global"), ("ZIG_LOCAL_CACHE_DIR", "c4cf0-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C4CF0_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C4CF0.o", ROOT / "build/research/func_800C4CF0.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C4CF0.ld"),
        "--gc-sections", "-u", NAME, f"--defsym=func_800C03A8={LOGGER:#x}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def encode(rows):
    return b"".join(struct.pack(">II", key & 0xFFFFFFFF, value & 0xFFFFFFFF) for key, value in rows)

def run(dol, elf, candidate, rows, key):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    cpu = machine.cpu
    cpu.mem_write(TABLE, encode(rows))
    cpu.mem_write(LOGGER, bytes.fromhex("4e800020"))
    logs = []
    def hook(uc, pc, size, user):
        if pc == LOGGER:
            logs.append((uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4)))
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, key & 0xFFFFFFFF)
    cpu.emu_start(machine.symbols[NAME], STOP, count=4000)
    after = [struct.unpack(">II", bytes(cpu.mem_read(TABLE + i * 8, 8))) for i in range(64)]
    return cpu.reg_read(UC_PPC_REG_3), after, logs

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    base = [(0x1000 + i, 0xA5000000 + i) for i in range(64)]
    fixtures = []
    for i in (0, 1, 31, 63):
        fixtures.append((base, base[i][0], i))
    duplicate = list(base)
    duplicate[54] = (base[31][0], 0xDEADBEEF)
    fixtures.append((duplicate, base[31][0], 31))
    fixtures.append((base, 0x7FFFFFFF, None))
    for rows, key, found_index in fixtures:
        before = list(rows)
        expected_rows = list(rows)
        expected_logs = []
        expected_result = 1
        if found_index is None:
            expected_result = 0
            expected_logs = [(LOG_FORMAT, key & 0xFFFFFFFF)]
        else:
            expected_rows[found_index] = (0xFFFFFFFF, 0xFFFFFFFF)
        original = run(dol, elf, False, rows, key)
        candidate = run(dol, elf, True, rows, key)
        expected = (expected_result, expected_rows, expected_logs)
        if original != candidate or candidate != expected:
            raise SystemExit(f"key={key:#x} found={found_index}: DOL={original}, C={candidate}, expected={expected}")
    tracked = ["research/func_800C4CF0_candidates.cpp", "research/func_800C4CF0.ld", "tools/verify_func_800C4CF0.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return, all 64 table entries and miss logger arguments for first/early/middle/final hits, duplicate key, and absent key",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C4CF0.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C4CF0.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C4CF0-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C table removal cases for {NAME}")

if __name__ == "__main__":
    main()
