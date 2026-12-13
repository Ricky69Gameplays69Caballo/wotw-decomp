"""Differentially verify the original two-voice audio cue initializer."""
import hashlib
import json
import os
import random
import struct
import subprocess
from pathlib import Path

from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STACK, STOP
from dol import Dol
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6,
                               UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

NAME = "func_800C1734"
ADDRESS = 0x800C1734
ALLOCATOR = 0x800C1A10
SDA = 0x802613A0
GLOBAL = 0x80204970
CONTEXT = 0x81300000
RECORDS = 0x81310000
ALLOC0 = 0x81320000
ALLOC1 = 0x81321000
REPORT = ROOT / "build/research/func-800c1734-verification.json"
SOURCE = ROOT / "research/func_800C1734_candidates.cpp"
LINKER = ROOT / "research/func_800C1734_candidate.ld"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def put_u32(cpu, address, value):
    cpu.mem_write(address, struct.pack(">I", value & 0xFFFFFFFF))


def setup(machine, index, allocator_tag, record_seed, global_seed):
    cpu = machine.cpu
    rng = random.Random(record_seed)
    global_rng = random.Random(global_seed)
    cpu.mem_write(GLOBAL, bytes(global_rng.randrange(256) for _ in range(0x100)))
    put_u32(cpu, GLOBAL + 0xC4, 0x81330000)
    put_u32(cpu, GLOBAL + 0xC8, allocator_tag)
    cpu.mem_write(CONTEXT, bytes(0x20))
    put_u32(cpu, CONTEXT + 0x10, RECORDS)
    put_u32(cpu, CONTEXT + 0x14, 0x81340000)
    put_u32(cpu, 0x81340000, index)
    # Include all records up to index and neighboring payload bytes.
    extent = (index + 1) * 0xC8 + 0x20
    cpu.mem_write(RECORDS, bytes(rng.randrange(256) for _ in range(extent)))
    cpu.mem_write(ALLOC0, bytes([0xA5]) * 0x200)
    cpu.mem_write(ALLOC1, bytes([0x5A]) * 0x200)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, CONTEXT)


def invoke(machine):
    cpu = machine.cpu
    allocations = []
    returned = [ALLOC0, ALLOC1]

    def hook(uc, address, size, user_data):
        if address == ALLOCATOR:
            allocations.append(tuple(uc.reg_read(reg) for reg in (
                UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6)))
            uc.reg_write(UC_PPC_REG_3, returned[len(allocations) - 1])
            uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))

    handle = cpu.hook_add(UC_HOOK_CODE, hook, begin=ALLOCATOR, end=ALLOCATOR)
    try:
        entry = machine.symbols[NAME]
        cpu.emu_start(entry, STOP, count=100000)
    finally:
        cpu.hook_del(handle)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{NAME} stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")
    if len(allocations) != 2:
        raise AssertionError(f"expected two allocator calls, saw {allocations}")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_13) != SDA:
        raise AssertionError("stack or SDA register was not preserved")
    saved = tuple(cpu.reg_read(UC_PPC_REG_0 + n) for n in range(14, 32))
    state = bytes(cpu.mem_read(GLOBAL, 0x100))
    voices = (bytes(cpu.mem_read(ALLOC0, 0x200)),
              bytes(cpu.mem_read(ALLOC1, 0x200)))
    records = bytes(cpu.mem_read(RECORDS,
                                 struct.unpack(">I", cpu.mem_read(0x81340000, 4))[0] * 0xC8 + 0xE8))
    return allocations, state, voices, records, saved


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    obj = ROOT / "build/research/func_800C1734_candidate_verified.o"
    elf = ROOT / "build/research/func_800C1734_candidate_verified.elf"
    cache_root = ROOT / "build/func-800c1734-verifier-cache"
    (cache_root / "global").mkdir(parents=True, exist_ok=True)
    (cache_root / "local").mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["ZIG_GLOBAL_CACHE_DIR"] = str(cache_root / "global")
    env["ZIG_LOCAL_CACHE_DIR"] = str(cache_root / "local")
    compile_command = [str(zig), "c++", "-target", "powerpc-freestanding-none",
                       "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti",
                       "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
                       "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I",
                       str(ROOT / "include"), "-I", str(ROOT), "-c", str(SOURCE),
                       "-o", str(obj)]
    link_command = [str(linker), "-m", "elf32ppc", "-T", str(LINKER), str(obj),
                    "-o", str(elf)]
    subprocess.run(compile_command, cwd=ROOT, env=env, check=True)
    subprocess.run(link_command, cwd=ROOT, check=True)
    commands = [compile_command, link_command]
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {NAME: (ADDRESS, None)})
    candidate = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf)
    rng = random.Random(0xC1734)
    indices = [0, 1, 2, 3, 7, 16, 31, 63, 127, 255]
    indices.extend(rng.randrange(256) for _ in range(118))
    cases = []
    for case, index in enumerate(indices):
        allocator_tag = rng.randrange(1, 0x40000000)
        seed = rng.getrandbits(32)
        global_seed = rng.getrandbits(32)
        setup(original, index, allocator_tag, seed, global_seed)
        observed_original = invoke(original)
        setup(candidate, index, allocator_tag, seed, global_seed)
        observed_candidate = invoke(candidate)
        if observed_original != observed_candidate:
            raise AssertionError({"case": case, "index": index,
                                  "original": observed_original,
                                  "candidate": observed_candidate})
        calls = observed_original[0]
        if calls[0] != (RECORDS + index * 0xC8 + 8, 0x81330000,
                        (allocator_tag - 1) & 0xFFFFFFFF, 0):
            raise AssertionError({"case": case, "first_allocator": calls[0]})
        if calls[1] != (RECORDS + index * 0xC8 + 0x68, allocator_tag,
                        (allocator_tag + 0x7FFF) & 0xFFFFFFFF, 1):
            raise AssertionError({"case": case, "second_allocator": calls[1]})
        if struct.unpack(">I", observed_original[1][4:8])[0] != 1:
            raise AssertionError("audio initialization flag was not set")
        cases.append(index)

    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: ADDRESS},
        "function": {"name": NAME, "address": ADDRESS, "size": 268},
        "candidate_symbol": NAME,
        "dependencies": ["func_800C1A10 (OS-backed allocator intercepted)",
                         "func_800C4B64", "func_800C5A54"],
        "source_sha256": {
            "baserom.dol": sha(dol_path),
            "research/func_800C1734_candidates.cpp": sha(SOURCE),
            "research/func_800C1734_candidate.ld": sha(LINKER),
            "tools/verify_func_800C1734.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/func_800C1734_candidate_verified.elf",
        "elf_sha256": sha(elf), "compile_commands": commands,
        "scope": (f"{len(cases)} pristine-DOL whole-function comparisons for cue "
                  "indices 0..255, randomized record bytes and allocator limits; "
                  "the OS-backed allocator at 0x800C1A10 is intercepted identically "
                  "in original and candidate runs, while original voice setup helpers "
                  "execute unchanged. Compares allocator arguments, complete audio "
                  "state block, both initialized voice records, cue table bytes, and "
                  "callee-saved registers plus stack/SDA preservation."),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases),
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
