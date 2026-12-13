"""Differentially verify signed animation-channel stepping against the DOL."""
import hashlib
import json
import os
import random
import struct
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
    UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_14, UC_PPC_REG_FPR14,
    UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER,
    UC_PPC_REG_FPSCR, UC_PPC_REG_MSR)

NAME, ADDRESS, CHANNEL = "func_800D05F8", 0x800D05F8, 0x816D8000
SOURCE = ROOT / "research/func_800D05F8_candidates.cpp"
LINKER = ROOT / "research/func_800D05F8.ld"
REPORT = ROOT / "build/research/func-800D05F8-verification.json"


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "d05f8-zig-global"),
                         ("ZIG_LOCAL_CACHE_DIR", "d05f8-zig-local")):
        path = ROOT / "build" / dirname
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    obj, elf = ROOT / "build/research/func_800D05F8.o", ROOT / "build/research/func_800D05F8.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(SOURCE), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER), "--gc-sections", "-u", NAME,
        str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def execute(dol, elf, candidate, seed, step, bound, value):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None)
    c = machine.cpu
    rng = random.Random(seed)
    for i in range(32):
        c.reg_write(UC_PPC_REG_0 + i, rng.getrandbits(32))
    for i in range(18):
        c.reg_write(UC_PPC_REG_FPR14 + i, rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1, STACK)
    c.reg_write(UC_PPC_REG_2, 0x802713A0)
    c.reg_write(UC_PPC_REG_13, 0x802613A0)
    c.reg_write(UC_PPC_REG_LR, STOP)
    c.reg_write(UC_PPC_REG_CR, rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_CTR, rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER, rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_FPSCR, 0)
    c.reg_write(UC_PPC_REG_MSR, 0x2000)
    record = bytearray(rng.randbytes(0x20))
    struct.pack_into(">i", record, 0x08, step)
    struct.pack_into(">i", record, 0x0C, bound)
    struct.pack_into(">i", record, 0x10, value)
    c.mem_write(CHANNEL, bytes(record))
    c.reg_write(UC_PPC_REG_3, CHANNEL)
    entry = machine.symbols[NAME] if candidate else ADDRESS
    c.emu_start(entry, STOP, count=10000)
    saved_gprs = tuple(c.reg_read(UC_PPC_REG_14 + i) for i in range(18))
    saved_fprs = tuple(c.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18))
    return (bytes(c.mem_read(CHANNEL, 0x20)), c.reg_read(UC_PPC_REG_1),
        c.reg_read(UC_PPC_REG_2), c.reg_read(UC_PPC_REG_13),
        c.reg_read(UC_PPC_REG_LR), saved_gprs, saved_fprs,
        c.reg_read(UC_PPC_REG_CR) & 0x00FFF000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if dol.sha1 != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab":
        raise ValueError("wrong DOL revision")
    elf = build()
    cases = [(step, bound, value) for step in (-100, -1, 0, 1, 100)
             for bound in (-10, -1, 0, 1, 10)
             for value in (-11, -10, -9, -2, -1, 0, 1, 2, 9, 10, 11)]
    cases += [(0x7FFFFFFF, 0x7FFFFFFF, 1), (1, 0x7FFFFFFF, 0x7FFFFFFF),
              (-1, -0x80000000, 0x7FFFFFFF), (-0x7FFFFFFF, 0x7FFFFFFF, 0x7FFFFFFF),
              (1, -0x80000000, 0x7FFFFFFF), (-1, 0x7FFFFFFF, -0x80000000)]
    rng = random.Random(0xD05F8)
    cases += [(rng.randint(-0x80000000, 0x7FFFFFFF),
               rng.randint(-0x80000000, 0x7FFFFFFF),
               rng.randint(-0x80000000, 0x7FFFFFFF)) for _ in range(1000)]
    for index, (step, bound, value) in enumerate(cases):
        seed = 0xD05F8000 + index
        expected = execute(dol, elf, False, seed, step, bound, value)
        actual = execute(dol, elf, True, seed, step, bound, value)
        if expected != actual:
            raise AssertionError({"case": index, "inputs": (step, bound, value),
                "memory_equal": expected[0] == actual[0],
                "expected_value": struct.unpack_from(">i", expected[0], 0x10)[0],
                "actual_value": struct.unpack_from(">i", actual[0], 0x10)[0],
                "stack_sda_lr_equal": expected[1:5] == actual[1:5],
                "saved_gprs_equal": expected[5] == actual[5],
                "saved_fprs_equal": expected[6] == actual[6], "cr_equal": expected[7] == actual[7]})
    tracked = [SOURCE, LINKER, Path(__file__), ROOT / "tools/ppc_harness.py", ROOT / "tools/dol.py", ROOT / "baserom.dol"]
    report = {"status": "passed", "name": NAME, "address": ADDRESS, "size": 92,
        "dol_sha1": dol.sha1, "cases": len(cases), "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: ADDRESS},
        "scope": "Compares the complete 0x20-byte animation-channel record, stack/SDA/LR, saved GPR/FPR state and preserved CR for all sign and bound relationships, equality/adjacency cases, signed wraparound edges, and 1000 deterministic randomized signed 32-bit step/bound/value tuples.",
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800D05F8.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL differential cases")


if __name__ == "__main__":
    main()
