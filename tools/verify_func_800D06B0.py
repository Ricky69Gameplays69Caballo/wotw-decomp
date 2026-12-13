"""Differentially verify renderer animation-channel advancement and interpolation."""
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

NAME, ADDRESS = "func_800D06B0", 0x800D06B0
CHANNEL, TABLE = 0x816D9000, 0x81700000
SOURCE = ROOT / "research/func_800D06B0_candidates.cpp"
CONVERTER = ROOT / "research/cvt_fp2unsigned_candidates.cpp"
LINKER = ROOT / "research/func_800D06B0.ld"
REPORT = ROOT / "build/research/func-800D06B0-verification.json"


def compile_obj(zig, source, output, env):
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(output)], cwd=ROOT, env=env, check=True)


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "d06b0-zig-global"),
                         ("ZIG_LOCAL_CACHE_DIR", "d06b0-zig-local")):
        path = ROOT / "build" / dirname
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    obj = ROOT / "build/research/func_800D06B0.o"
    converter_obj = ROOT / "build/research/cvt_fp2unsigned_candidates.o"
    elf = ROOT / "build/research/func_800D06B0.elf"
    compile_obj(zig, SOURCE, obj, env)
    compile_obj(zig, CONVERTER, converter_obj, env)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER), "--gc-sections", "-u", NAME,
        str(obj), str(converter_obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf, converter_obj


def setup(machine, seed, step, timer, count, index, current, next_value, table_values):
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
    table_data = b"".join(struct.pack(">f", item) for item in table_values)
    c.mem_write(TABLE, table_data)
    record = bytearray(rng.randbytes(0x30))
    struct.pack_into(">I", record, 0x00, TABLE)
    struct.pack_into(">I", record, 0x04, count)
    struct.pack_into(">f", record, 0x08, step)
    struct.pack_into(">I", record, 0x0C, index)
    struct.pack_into(">f", record, 0x10, timer)
    struct.pack_into(">f", record, 0x14, current)
    struct.pack_into(">f", record, 0x18, next_value)
    c.mem_write(CHANNEL, bytes(record))
    c.reg_write(UC_PPC_REG_3, CHANNEL)


def execute(dol, elf, candidate, seed, fixture):
    step, timer, count, index, current, next_value, table_values = fixture
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None)
    setup(machine, seed, step, timer, count, index, current, next_value, table_values)
    c = machine.cpu
    entry = machine.symbols[NAME] if candidate else ADDRESS
    c.emu_start(entry, STOP, count=50000)
    saved_gprs = tuple(c.reg_read(UC_PPC_REG_14 + i) for i in range(18))
    saved_fprs = tuple(c.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18))
    return (bytes(c.mem_read(CHANNEL, 0x30)), bytes(c.mem_read(TABLE, len(table_values) * 4)),
        c.reg_read(UC_PPC_REG_1), c.reg_read(UC_PPC_REG_2), c.reg_read(UC_PPC_REG_13),
        c.reg_read(UC_PPC_REG_LR), saved_gprs, saved_fprs,
        c.reg_read(UC_PPC_REG_CR) & 0x00FFF000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if dol.sha1 != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab":
        raise ValueError("wrong DOL revision")
    elf, converter_obj = build()
    cases = []
    table_counts = (1, 2, 3, 7, 16, 64)
    for count in table_counts:
        table_values = tuple((i * 0.375) - 2.0 for i in range(count))
        for step in (-0.75, -0.25, 0.0, 0.125, 0.5, 0.75, 1.0, 1.25, 2.5, 12.0):
            for timer in (-0.5, 0.0, 0.25, 0.75, 0.875, 0.999, 1.0, 1.25, 2.0, 17.0):
                for index in (0, count - 1):
                    cases.append((step, timer, count, index, 0.625, -1.25, table_values))
    rng = random.Random(0xD06B0)
    for _ in range(250):
        count = rng.choice(table_counts)
        table_values = tuple(rng.uniform(-4.0, 4.0) for _ in range(count))
        cases.append((rng.uniform(-0.9, 2.5), rng.uniform(-0.9, 20.0), count,
                      rng.randrange(count), rng.uniform(-5.0, 5.0),
                      rng.uniform(-5.0, 5.0), table_values))
    for index, fixture in enumerate(cases):
        seed = 0xD06B0000 + index
        expected = execute(dol, elf, False, seed, fixture)
        actual = execute(dol, elf, True, seed, fixture)
        if expected != actual:
            exp_timer = struct.unpack_from(">f", expected[0], 0x10)[0]
            act_timer = struct.unpack_from(">f", actual[0], 0x10)[0]
            exp_result = struct.unpack_from(">f", expected[0], 0x1C)[0]
            act_result = struct.unpack_from(">f", actual[0], 0x1C)[0]
            raise AssertionError({"case": index, "fixture": fixture[:6],
                "memory_equal": expected[0] == actual[0], "table_equal": expected[1] == actual[1],
                "timer": (exp_timer, act_timer), "interpolation": (exp_result, act_result),
                "stack_abi_equal": expected[2:6] == actual[2:6],
                "saved_gprs_equal": expected[6] == actual[6], "saved_fprs_equal": expected[7] == actual[7],
                "cr_equal": expected[8] == actual[8]})
    tracked = [SOURCE, CONVERTER, LINKER, Path(__file__), ROOT / "tools/ppc_harness.py", ROOT / "tools/dol.py", ROOT / "baserom.dol"]
    report = {"status": "passed", "name": NAME, "address": ADDRESS, "size": 180,
        "dol_sha1": dol.sha1, "cases": len(cases), "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: ADDRESS},
        "dependencies": ["__cvt_fp2unsigned executes as its previously verified compiled C candidate"],
        "scope": "Compares the complete 0x30-byte channel state, unchanged sample table, stack/SDA/LR, saved GPR/FPR state and preserved CR across timer threshold crossings, positive/negative/zero increments, count/index wrap, all listed valid table lengths, interpolation endpoints, and 250 deterministic randomized finite fixtures. The previously verified C __cvt_fp2unsigned candidate executes in the candidate path.",
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800D06B0.elf", "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest(),
        "converter_object_path": "build/research/cvt_fp2unsigned_candidates.o",
        "converter_object_sha256": hashlib.sha256(converter_obj.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL differential cases")


if __name__ == "__main__":
    main()
