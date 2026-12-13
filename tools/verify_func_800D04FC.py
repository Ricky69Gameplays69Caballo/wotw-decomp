"""Differentially verify the renderer scale lookup against the pristine DOL."""
import hashlib
import json
import os
import random
import subprocess
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
    UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_14, UC_PPC_REG_FPR14,
    UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_PC, UC_PPC_REG_CR,
    UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR)

NAME, ADDRESS = "func_800D04FC", 0x800D04FC
SOURCE = ROOT / "research/func_800D04FC_candidates.cpp"
LINKER = ROOT / "research/func_800D04FC.ld"
REPORT = ROOT / "build/research/func-800D04FC-verification.json"


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "d04fc-zig-global"),
                         ("ZIG_LOCAL_CACHE_DIR", "d04fc-zig-local")):
        path = ROOT / "build" / dirname
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    obj, elf = ROOT / "build/research/func_800D04FC.o", ROOT / "build/research/func_800D04FC.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(SOURCE), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER), "--gc-sections", "-u", NAME,
        str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def execute(dol, elf, candidate, value):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None)
    c = machine.cpu
    rng = random.Random((value & 0xFFFFFFFF) ^ 0xD04FC)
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
    c.reg_write(UC_PPC_REG_3, value & 0xFFFFFFFF)
    before = bytes(c.mem_read(0x8018F020, 0x240)) + bytes(c.mem_read(0x8025ADC8, 4))
    entry = machine.symbols[NAME] if candidate else ADDRESS
    try:
        c.emu_start(entry, STOP, count=10000)
    except Exception as exc:
        pc = c.reg_read(UC_PPC_REG_PC)
        raise RuntimeError({"input": value, "pc": hex(pc), "instruction": bytes(c.mem_read(pc, 4)).hex()}) from exc
    nonvolatile_gprs = tuple(c.reg_read(UC_PPC_REG_14 + i) for i in range(18))
    nonvolatile_fprs = tuple(c.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18))
    after = bytes(c.mem_read(0x8018F020, 0x240)) + bytes(c.mem_read(0x8025ADC8, 4))
    return (c.reg_read(UC_PPC_REG_FPR1), c.reg_read(UC_PPC_REG_1),
        c.reg_read(UC_PPC_REG_LR), nonvolatile_gprs, nonvolatile_fprs,
        c.reg_read(UC_PPC_REG_CR) & 0x00FFF000, before, after)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if dol.sha1 != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab":
        raise ValueError("wrong DOL revision")
    elf = build()
    values = [0, 1, 99, 100, 101, 1199, 1200, 1201, 1299, 1300,
              -1, -99, -100, -101, -1199, -1200, -1201, -1299, -1300,
              -50000, 50000, -250000, 250000]
    values += [i for i in range(-5000, 5001, 7)]
    rng = random.Random(0xD04FC)
    values += [rng.randint(-250000, 250000) for _ in range(1500)]
    for index, value in enumerate(values):
        expected = execute(dol, elf, False, value)
        actual = execute(dol, elf, True, value)
        if expected != actual:
            f32 = lambda x: struct.unpack(">f", struct.pack(">I", x))[0]
            raise AssertionError({"case": index, "input": value,
                "expected_float": f32(expected[0]), "actual_float": f32(actual[0]),
                "float_bits": (hex(expected[0]), hex(actual[0])),
                "stack_lr_equal": expected[1:3] == actual[1:3],
                "nonvolatile_gprs_equal": expected[3] == actual[3],
                "nonvolatile_fprs_equal": expected[4] == actual[4],
                "cr_equal": expected[5] == actual[5], "table_unchanged": expected[6:] == actual[6:]})
    tracked = [SOURCE, LINKER, Path(__file__), ROOT / "tools/ppc_harness.py", ROOT / "tools/dol.py", ROOT / "baserom.dol"]
    report = {"status": "passed", "name": NAME, "address": ADDRESS, "size": 252,
        "dol_sha1": dol.sha1, "cases": len(values), "calls_compared": {NAME: len(values)},
        "per_function_addresses": {NAME: ADDRESS},
        "scope": "Compares float return bits, stack/LR, saved GPR/FPR state, CR, and immutable lookup/zero-scale data for zero, positive/negative hundred and 1200 boundaries, large in-domain signed values, every seventh value from -5000 through 5000, and 1500 deterministic randomized inputs from -250000 through 250000. The lookup table and zero fallback are read from the pristine DOL in both executions; out-of-domain table indices are excluded.",
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800D04FC.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(values)} pristine-DOL differential cases")


if __name__ == "__main__":
    main()
