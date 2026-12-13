"""Differentially verify the shared PSR renderer cursor-advance wrapper."""
import hashlib
import json
import os
import random
import struct
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3, UC_PPC_REG_13,
    UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR,
    UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
)

NAME = "func_800B1EC4"
ADDRESS = 0x800B1EC4
HELPER = 0x800B1C78
ENTRY = 0x81701000
OBJECT = 0x81702000
MEM = 0x81700000
MEM_SIZE = 0x30000
SOURCE = ROOT / "research/psr_renderer_cursor_advance_candidate.cpp"
LINKER = ROOT / "research/psr_renderer_cursor_advance_candidate.ld"
REPORT = ROOT / "build/research/psr-renderer-cursor-advance-verification.json"


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "psr-cursor-advance-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "psr-cursor-advance-zig-local")):
        path = ROOT / "build" / name
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    obj = ROOT / "build/research/psr_renderer_cursor_advance_candidate.o"
    elf = ROOT / "build/research/psr_renderer_cursor_advance_candidate.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"), "-c",
        str(SOURCE), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def execute(dol, elf, candidate, seed, initial_index, count, array_ptr,
            helper_result, helper_write):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None)
    cpu = machine.cpu
    rng = random.Random(seed)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, rng.getrandbits(32))
    for i in range(18):
        cpu.reg_write(UC_PPC_REG_FPR14 + i, rng.getrandbits(64))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_2, 0x802713A0)
    cpu.reg_write(UC_PPC_REG_3, ENTRY)
    cpu.reg_write(UC_PPC_REG_13, 0x802613A0)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_CR, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_CTR, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_XER, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_FPSCR, 0)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.mem_write(MEM, bytes(rng.randbytes(MEM_SIZE)))

    # The renderer object is non-null in reachable cursors. Its count and data
    # pointer independently gate advancement; the array itself is not read here.
    cpu.mem_write(ENTRY + 0x0C, struct.pack(">I", initial_index & 0xFFFFFFFF))
    cpu.mem_write(ENTRY + 0x10, struct.pack(">I", OBJECT))
    cpu.mem_write(OBJECT + 0x20, struct.pack(">I", array_ptr & 0xFFFFFFFF))
    cpu.mem_write(OBJECT + 0x24, struct.pack(">I", count & 0xFFFFFFFF))
    calls = []

    def dependency(uc, address, size, user):
        cursor = uc.reg_read(UC_PPC_REG_3)
        fields = bytes(uc.mem_read(cursor + 0x1C, 0x24))
        calls.append((cursor, fields))
        uc.mem_write(cursor + 0x34, struct.pack(">I", helper_write & 0xFFFFFFFF))
        uc.reg_write(UC_PPC_REG_3, helper_result & 0xFFFFFFFF)
        uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))

    cpu.hook_add(UC_HOOK_CODE, dependency, begin=HELPER, end=HELPER)
    cpu.emu_start(machine.symbols[NAME] if candidate else ADDRESS, STOP, count=100000)
    return (bytes(cpu.mem_read(MEM, MEM_SIZE)), calls,
        cpu.reg_read(UC_PPC_REG_3),
        tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(32) if i in range(14, 32)),
        tuple(cpu.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18)),
        tuple(cpu.reg_read(r) for r in (UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_13, UC_PPC_REG_LR)))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n')
    dol = Dol(ROOT / "baserom.dol")
    elf = build()
    scenarios = []
    rng = random.Random(0xB1EC4)
    # Count/pointer/index boundaries, including 32-bit cursor wrap.
    for count in (0, 1, 2, 7, 0xFFFFFFFF):
        for index in (0, 1, 2, 6, 0xFFFFFFFE, 0xFFFFFFFF):
            for array_ptr in (0, MEM + 0x4000):
                scenarios.append((index, count, array_ptr, rng.getrandbits(32), rng.getrandbits(32)))
    for _ in range(300):
        scenarios.append((rng.getrandbits(32), rng.choice((0, 1, 2, 3, 8, 0x7FFFFFFF, 0xFFFFFFFF)),
                          rng.choice((0, MEM + 0x4000, 0xFFFFFFFF)), rng.getrandbits(32), rng.getrandbits(32)))

    for i, (index, count, array_ptr, helper_result, helper_write) in enumerate(scenarios):
        seed = 0xB1EC4000 + i
        reference = execute(dol, elf, False, seed, index, count, array_ptr, helper_result, helper_write)
        candidate = execute(dol, elf, True, seed, index, count, array_ptr, helper_result, helper_write)
        if reference != candidate:
            raise AssertionError({"case": i, "index": index, "count": count, "array": array_ptr,
                "equal_parts": [reference[j] == candidate[j] for j in range(len(reference))],
                "calls": (reference[1], candidate[1])})

    tracked = [SOURCE, LINKER, Path(__file__), ROOT / "tools/ppc_harness.py",
               ROOT / "tools/dol.py", ROOT / "baserom.dol"]
    report = {"status": "passed", "name": NAME, "address": ADDRESS, "size": 148,
        "cases": len(scenarios), "dol_sha1": dol.sha1, "calls_compared": {NAME: len(scenarios)},
        "per_function_addresses": {NAME: ADDRESS},
        "dependencies": ["func_800B1C78 intercepted identically; cursor argument and pre-call reset bytes captured, configured return and mutation applied"],
        "scope": "Cursor object/count gates, 32-bit index increment and limit, iteration-state reset, helper call condition/argument/result, final memory and ABI-preserved state. func_800B1C78 internals are excluded.",
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/psr_renderer_cursor_advance_candidate.elf",
        "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(scenarios)} pristine-DOL renderer cursor comparisons")


if __name__ == "__main__":
    main()
