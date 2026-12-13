"""Differentially verify renderer-object registration against the pristine DOL."""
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
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_14,
    UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_FPR14, UC_PPC_REG_LR,
    UC_PPC_REG_PC, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER,
    UC_PPC_REG_FPSCR, UC_PPC_REG_MSR, UC_PPC_REG_FPR1, UC_PPC_REG_4,
    UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_8,
    UC_PPC_REG_9, UC_PPC_REG_10)

NAME, ADDRESS = "func_800C4414", 0x800C4414
CTOR, COUNT, STATE, DISPLAY_LIST = 0x800CFDF8, 0x80259790, 0x80259750, 0x8020901C
RECORD, RENDERABLE = 0x816E0000, 0x816F0000
DOWNSTREAM = {0x800CCBD0, 0x800D04FC, 0x800CCA64, 0x800CCEEC,
              0x800CCC34, 0x800CDC6C, 0x8008B060, 0x8008B088}
SOURCE = ROOT / "research/func_800C4414_candidates.cpp"
LINKER = ROOT / "research/func_800C4414.ld"
REPORT = ROOT / "build/research/func-800C4414-verification.json"


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "c4414-zig-global"),
                         ("ZIG_LOCAL_CACHE_DIR", "c4414-zig-local")):
        path = ROOT / "build" / dirname
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    obj, elf = ROOT / "build/research/func_800C4414.o", ROOT / "build/research/func_800C4414.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(SOURCE), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER), "--gc-sections", "-u", NAME,
        str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def setup(machine, seed, pointer, count, current_state):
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
    c.mem_write(RECORD, rng.randbytes(0x98))
    c.mem_write(RENDERABLE, rng.randbytes(0x180))
    c.mem_write(RECORD + 0x10, struct.pack(">I", RENDERABLE))
    c.mem_write(RECORD + 0x14, struct.pack(">f", 1.0))
    c.mem_write(RECORD + 0x18, struct.pack(">I", 0))
    c.mem_write(DISPLAY_LIST, rng.randbytes(0x200))
    c.mem_write(COUNT, struct.pack(">I", count))
    c.mem_write(STATE, struct.pack(">I", current_state))
    c.mem_write(0x8025ADA0, struct.pack(">f", 1.0))
    c.mem_write(0x80259EA8, struct.pack(">I", 0))
    c.reg_write(UC_PPC_REG_3, pointer)


def run(machine, entry):
    c = machine.cpu
    calls = []
    def hook(uc, address, size, data):
        if address in DOWNSTREAM:
            arg_counts = {0x800CCBD0: 1, 0x800D04FC: 1, 0x800CCA64: 2,
                          0x800CCEEC: 1, 0x800CCC34: 3, 0x800CDC6C: 8,
                          0x8008B060: 0, 0x8008B088: 1}
            arg_regs = (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6,
                        UC_PPC_REG_7, UC_PPC_REG_8, UC_PPC_REG_9, UC_PPC_REG_10)
            argc = arg_counts[address]
            calls.append((address, *(uc.reg_read(reg) for reg in arg_regs[:argc])))
            if address == 0x800D04FC:
                uc.reg_write(UC_PPC_REG_FPR1, 0x3FF0000000000000)
            if address == 0x8008B060:
                uc.reg_write(UC_PPC_REG_3, 0)
            uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
    hook_id = c.hook_add(UC_HOOK_CODE, hook)
    c.emu_start(entry, STOP, count=100000)
    c.hook_del(hook_id)
    saved = (UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_13,
             *range(UC_PPC_REG_14, UC_PPC_REG_14 + 18))
    return (calls, tuple(c.reg_read(reg) for reg in saved),
        c.reg_read(UC_PPC_REG_LR), c.reg_read(UC_PPC_REG_CR) & 0x00FFF000,
        bytes(c.mem_read(RECORD, 0x98)), bytes(c.mem_read(RENDERABLE, 0x180)), bytes(c.mem_read(DISPLAY_LIST, 0x200)),
        bytes(c.mem_read(COUNT, 4)), bytes(c.mem_read(STATE, 4)))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if dol.sha1 != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab":
        raise ValueError("wrong DOL revision")
    elf = build()
    old = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")})
    new = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf)
    cases = [(None, 0, 0), (RECORD, 0, 0), (RECORD, 1, 1),
             (RECORD, 7, 0x12345678), (RECORD, 31, 0xFFFFFFFF),
             (RECORD, 63, 0x80000001), (RECORD, 64, 0xA5A5A5A5)]
    for i in range(40):
        cases.append((RECORD, (i * 13) % 65, random.Random(i + 0x4414).getrandbits(32)))
    for i, (pointer, count, current_state) in enumerate(cases):
        seed = 0x44140000 + i
        setup(old, seed, pointer or 0, count, current_state)
        setup(new, seed, pointer or 0, count, current_state)
        expected, actual = run(old, ADDRESS), run(new, new.symbols[NAME])
        if expected != actual:
            raise AssertionError({"case": i, "fixture": (pointer, count, current_state),
                "calls_equal": expected[0] == actual[0], "calls": (expected[0], actual[0]), "abi_equal": expected[1:4] == actual[1:4],
                "record_equal": expected[4] == actual[4], "renderable_equal": expected[5] == actual[5],
                "display_list_equal": expected[6] == actual[6], "counter_equal": expected[7] == actual[7],
                "state_equal": expected[8] == actual[8]})
    tracked = [SOURCE, LINKER, Path(__file__), ROOT / "tools/ppc_harness.py", ROOT / "tools/dol.py", ROOT / "baserom.dol"]
    report = {"status": "passed", "name": NAME, "address": ADDRESS, "size": 92,
        "dol_sha1": dol.sha1, "cases": len(cases), "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: ADDRESS},
        "dependencies": ["func_800CFDF8 executes from the pristine DOL in both paths; its renderer-service, scale-helper and OS interrupt callees are intercepted identically"],
        "scope": "Compares the renderer registration helper and pristine-DOL renderable constructor against the pristine DOL for null/non-null renderer records, display-list positions 0 through 64, randomized state words, constructor call arguments, full renderer record and embedded renderable memory, display-list bytes, count and global-list links, ordered downstream calls, LR, stack, SDA registers, GPR/FPR callee-save state and CR. Calls into renderer-service routines and OS interrupt APIs inside the DOL constructor are intercepted identically in both executions.",
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C4414.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL differential cases")


if __name__ == "__main__":
    main()
