"""Differentially verify PSR renderer record payload allocation/decoding."""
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
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_13,
    UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR,
    UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
)

NAME = "func_800B1BE0"
ADDRESS = 0x800B1BE0
ALLOC_ERROR = 0x800B9E08
MEMCPY = 0x800827D0
MEM = 0x81700000
MEM_SIZE = 0x40000
OUT_COUNT, OUT_STRIDE = MEM + 0x1000, MEM + 0x1004
RECORD, INPUT, PAYLOAD, EXISTING = MEM + 0x2000, MEM + 0x3000, MEM + 0x8000, MEM + 0xC000
HEAP_BASE = MEM + 0x20000
GLOBAL_USED, GLOBAL_BASE, GLOBAL_TAIL, GLOBAL_LIMIT = 0x80188654, 0x80188650, 0x80188658, 0x801888F0
SOURCE = ROOT / "research/psr_renderer_record_decode_candidate.cpp"
LINKER = ROOT / "research/psr_renderer_record_decode_candidate.ld"
REPORT = ROOT / "build/research/psr-renderer-record-decode-verification.json"


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "psr-record-decode-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "psr-record-decode-zig-local")):
        path = ROOT / "build" / name
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    obj = ROOT / "build/research/psr_renderer_record_decode_candidate.o"
    elf = ROOT / "build/research/psr_renderer_record_decode_candidate.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"), "-c",
        str(SOURCE), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def execute(dol, elf, candidate, seed, count, stride, existing, used, limit, payload):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None)
    cpu = machine.cpu
    rng = random.Random(seed)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, rng.getrandbits(32))
    for i in range(18):
        cpu.reg_write(UC_PPC_REG_FPR14 + i, rng.getrandbits(64))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_2, 0x802713A0)
    cpu.reg_write(UC_PPC_REG_13, 0x802613A0)
    cpu.reg_write(UC_PPC_REG_3, OUT_COUNT)
    cpu.reg_write(UC_PPC_REG_4, OUT_STRIDE)
    cpu.reg_write(UC_PPC_REG_5, RECORD)
    cpu.reg_write(UC_PPC_REG_6, INPUT)
    flags = rng.getrandbits(32)
    cpu.reg_write(UC_PPC_REG_7, flags)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_CR, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_CTR, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_XER, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_FPSCR, 0)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.mem_write(MEM, bytes(rng.randbytes(MEM_SIZE)))
    cpu.mem_write(RECORD + 4, struct.pack(">I", EXISTING if existing else 0))
    cpu.mem_write(INPUT, struct.pack(">BBHI", stride & 0xFF, rng.randrange(256), count & 0xFFFF, PAYLOAD))
    size = count * stride
    if size <= MEM + MEM_SIZE - PAYLOAD:
        cpu.mem_write(PAYLOAD, payload[:size])
    cpu.mem_write(GLOBAL_BASE, struct.pack(">I", HEAP_BASE))
    cpu.mem_write(GLOBAL_USED, struct.pack(">I", used & 0xFFFFFFFF))
    cpu.mem_write(GLOBAL_TAIL, struct.pack(">I", 0))
    cpu.mem_write(GLOBAL_LIMIT, struct.pack(">I", limit & 0xFFFFFFFF))
    calls = {"copy": [], "allocation_error": []}

    def dependency(uc, address, insn_size, user):
        if address == MEMCPY:
            destination = uc.reg_read(UC_PPC_REG_3)
            source = uc.reg_read(UC_PPC_REG_4)
            size = uc.reg_read(UC_PPC_REG_5)
            payload = bytes(uc.mem_read(source, size)) if size else b""
            calls["copy"].append((destination, source, size, payload))
            if size:
                uc.mem_write(destination, payload)
            uc.reg_write(UC_PPC_REG_3, destination)
        else:
            calls["allocation_error"].append(uc.reg_read(UC_PPC_REG_3))
        uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))

    for address in (MEMCPY, ALLOC_ERROR):
        cpu.hook_add(UC_HOOK_CODE, dependency, begin=address, end=address)
    cpu.emu_start(machine.symbols[NAME] if candidate else ADDRESS, STOP, count=100000)
    return (bytes(cpu.mem_read(MEM, MEM_SIZE)), bytes(cpu.mem_read(GLOBAL_BASE, 12)),
        bytes(cpu.mem_read(GLOBAL_LIMIT, 4)), calls, cpu.reg_read(UC_PPC_REG_3),
        tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)),
        tuple(cpu.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18)),
        tuple(cpu.reg_read(r) for r in (UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_13, UC_PPC_REG_LR)))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n')
    dol = Dol(ROOT / "baserom.dol")
    elf = build()
    rng = random.Random(0xB1BE0)
    cases = []
    for count in (0, 1, 2, 15, 31, 32, 63, 127, 255, 1024):
        for stride in (0, 1, 2, 3, 4, 16, 31, 32, 64, 255):
            for existing in (False, True):
                raw_size = count * stride
                aligned = (raw_size + 31) & ~31
                for fail in (False, True):
                    used = rng.choice((0, 4, 0x80))
                    limit = used + aligned if fail else used + aligned + 1
                    cases.append((count, stride, existing, used, limit))
    for _ in range(320):
        count, stride = rng.randrange(0x1000), rng.randrange(256)
        aligned = (count * stride + 31) & ~31
        used = rng.randrange(0x100)
        limit = used + aligned if rng.random() < 0.5 else used + aligned + 1
        cases.append((count, stride, rng.random() < 0.2, used, limit))

    for i, (count, stride, existing, used, limit) in enumerate(cases):
        raw_size = count * stride
        if raw_size > MEM_SIZE - 0x21000:
            # Oversized requests are forced through the capacity failure path;
            # never let a fixture copy or write outside its mapped arena.
            limit = used + ((raw_size + 31) & ~31)
        payload = bytes(rng.randbytes(raw_size))
        seed = 0xB1BE0000 + i
        reference = execute(dol, elf, False, seed, count, stride, existing, used, limit, payload)
        candidate = execute(dol, elf, True, seed, count, stride, existing, used, limit, payload)
        if reference != candidate:
            differences = [j for j, (a, b) in enumerate(zip(reference[0], candidate[0])) if a != b]
            raise AssertionError({"case": i, "count": count, "stride": stride,
                "existing": existing, "used": used, "limit": limit,
                "equal_parts": [reference[j] == candidate[j] for j in range(len(reference))],
                "first_memory_differences": differences[:20],
                "memory_values": [(j, reference[0][j], candidate[0][j]) for j in differences[:5]],
                "return_values": (reference[4], candidate[4]),
                "saved_registers": (reference[5], candidate[5]),
                "stack_abi": (reference[7], candidate[7])})

    tracked = [SOURCE, LINKER, Path(__file__), ROOT / "tools/ppc_harness.py",
               ROOT / "tools/dol.py", ROOT / "baserom.dol"]
    report = {"status": "passed", "name": NAME, "address": ADDRESS, "size": 152,
        "cases": len(cases), "dol_sha1": dol.sha1, "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: ADDRESS},
        "dependencies": ["DOL allocator func_800B1AA8 executes in both runs; memcpy arguments and payload effects are captured and modeled identically; allocator capacity-error helper func_800B9E08 is intercepted"],
        "scope": "Input count/stride extraction, 32-byte payload sizing, existing-buffer gate, allocation/copy effects, record metadata, return pointer, and ABI-preserved state. Allocator and memcpy internals are excluded.",
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/psr_renderer_record_decode_candidate.elf",
        "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(cases)} pristine-DOL renderer record decoder comparisons")


if __name__ == "__main__":
    main()
