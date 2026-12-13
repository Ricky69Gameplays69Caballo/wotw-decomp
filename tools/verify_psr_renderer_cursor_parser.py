"""Differentially verify the shared renderer descriptor parser."""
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

NAME = "func_800B1C78"
ADDRESS = 0x800B1C78
ALLOC, REPORT_ERROR, PARSE_COMMAND = 0x800B1AA8, 0x800B9E08, 0x800B1BE0
MEM = 0x81700000
MEM_SIZE = 0x40000
CURSOR, OBJECT, ENTRY_ARRAY = MEM + 0x1000, MEM + 0x2000, MEM + 0x3000
ENTRY_DESC, COMMANDS, INPUTS = MEM + 0x4000, MEM + 0x5000, MEM + 0x6000
EXISTING_NODE, EXISTING_RECORDS, OLD_TAIL = MEM + 0x8000, MEM + 0x9000, MEM + 0xA000
HEAP_BASE = MEM + 0x20000
GLOBAL_USED, GLOBAL_BASE, GLOBAL_TAIL, GLOBAL_LIMIT = 0x80188654, 0x80188650, 0x80188658, 0x801888F0
SOURCE = ROOT / "research/psr_renderer_cursor_parser_candidate.cpp"
LINKER = ROOT / "research/psr_renderer_cursor_parser_candidate.ld"
REPORT = ROOT / "build/research/psr-renderer-cursor-parser-verification.json"


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "psr-cursor-parser-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "psr-cursor-parser-zig-local")):
        path = ROOT / "build" / name
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    obj = ROOT / "build/research/psr_renderer_cursor_parser_candidate.o"
    elf = ROOT / "build/research/psr_renderer_cursor_parser_candidate.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"), "-c",
        str(SOURCE), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def execute(dol, elf, candidate, seed, commands, flags, existing, used, limit, tail, outcomes):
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
    cpu.reg_write(UC_PPC_REG_3, CURSOR)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_CR, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_CTR, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_XER, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_FPSCR, 0)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.mem_write(MEM, bytes(rng.randbytes(MEM_SIZE)))

    cpu.mem_write(CURSOR + 0x0C, struct.pack(">I", 0))
    cpu.mem_write(CURSOR + 0x10, struct.pack(">I", OBJECT))
    cpu.mem_write(CURSOR + 0x18, struct.pack(">I", flags & 0xFFFFFFFF))
    cpu.mem_write(OBJECT + 0x20, struct.pack(">I", ENTRY_ARRAY))
    cpu.mem_write(ENTRY_ARRAY, struct.pack(">I", ENTRY_DESC))
    cpu.mem_write(ENTRY_ARRAY + 4, struct.pack(">I", EXISTING_NODE if existing else 0))
    cpu.mem_write(ENTRY_DESC + 8, struct.pack(">I", INPUTS))
    cpu.mem_write(ENTRY_DESC + 0x0C, struct.pack(">I", COMMANDS))
    for i, command in enumerate(commands):
        cpu.mem_write(COMMANDS + i * 8, struct.pack(">II", command, rng.getrandbits(32)))
        cpu.mem_write(INPUTS + i * 8, struct.pack(">II", command, rng.getrandbits(32)))
    cpu.mem_write(COMMANDS + len(commands) * 8, struct.pack(">II", 0xFF, 0))
    cpu.mem_write(INPUTS + len(commands) * 8, struct.pack(">II", 0xFF, 0))

    cpu.mem_write(GLOBAL_BASE, struct.pack(">I", HEAP_BASE))
    cpu.mem_write(GLOBAL_USED, struct.pack(">I", used & 0xFFFFFFFF))
    cpu.mem_write(GLOBAL_TAIL, struct.pack(">I", OLD_TAIL if tail else 0))
    cpu.mem_write(GLOBAL_LIMIT, struct.pack(">I", limit & 0xFFFFFFFF))
    cpu.mem_write(OLD_TAIL, struct.pack(">I", 0))
    if tail:
        cpu.mem_write(OLD_TAIL + 4, bytes(rng.randbytes(0x20)))
    if existing:
        cpu.mem_write(EXISTING_NODE + 0x0C, struct.pack(">I", EXISTING_RECORDS))

    traces = {"parse": [], "report": [], "alloc_error": []}

    def hook(uc, address, size, user):
        if address == PARSE_COMMAND:
            out_index = uc.reg_read(UC_PPC_REG_3)
            out_kind = uc.reg_read(UC_PPC_REG_4)
            output = uc.reg_read(UC_PPC_REG_5)
            source = uc.reg_read(UC_PPC_REG_6)
            call_flags = uc.reg_read(UC_PPC_REG_7)
            call_number = len(traces["parse"])
            result, index_value, kind_value = outcomes[call_number % len(outcomes)]
            token = bytes(uc.mem_read(source, 8))
            if not (MEM <= output <= MEM + MEM_SIZE - 16):
                raise AssertionError({"bad_output": hex(output), "out_index": hex(out_index),
                    "out_kind": hex(out_kind), "source": hex(source), "flags": call_flags,
                    "commands": commands, "existing": existing})
            traces["parse"].append((out_index, out_kind, output, source, call_flags,
                                    token, result, index_value, kind_value))
            uc.mem_write(out_index, struct.pack(">I", index_value))
            uc.mem_write(out_kind, struct.pack(">I", kind_value))
            uc.mem_write(output, bytes(((call_number + k) & 0xFF) for k in range(16)))
            uc.reg_write(UC_PPC_REG_3, result & 0xFFFFFFFF)
        elif address == REPORT_ERROR:
            traces["alloc_error"].append(uc.reg_read(UC_PPC_REG_3))
        else:
            cursor = uc.reg_read(UC_PPC_REG_3)
            message = uc.reg_read(UC_PPC_REG_4)
            traces["report"].append((cursor, message,
                bytes(uc.mem_read(cursor + 0x1C, 0x24))))
        uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))

    for address in (PARSE_COMMAND, REPORT_ERROR, 0x800B1B50):
        cpu.hook_add(UC_HOOK_CODE, hook, begin=address, end=address)
    cpu.emu_start(machine.symbols[NAME] if candidate else ADDRESS, STOP, count=200000)
    return (bytes(cpu.mem_read(MEM, MEM_SIZE)), bytes(cpu.mem_read(GLOBAL_BASE, 12)),
        bytes(cpu.mem_read(GLOBAL_LIMIT, 4)), traces, cpu.reg_read(UC_PPC_REG_3),
        tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)),
        tuple(cpu.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18)),
        tuple(cpu.reg_read(r) for r in (UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_13, UC_PPC_REG_LR)))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n')
    dol = Dol(ROOT / "baserom.dol")
    elf = build()
    rng = random.Random(0xB1C78)
    scenarios = []
    token_sets = [[], [0xFF], [0x0B], [0x0D], [9], [0x0B, 0x0D, 9],
                  [4, 0x0B, 7, 0x0D, 9], [0x0B, 0x0B, 0x0D, 9]]
    outcome_sets = [
        [(1, 0, 4), (1, 0, 4), (1, 0, 6)],
        [(0, 0, 4), (1, 0, 3), (1, 0, 5)],
        [(1, 0, 3), (1, 0, 4), (0, 0, 6)],
    ]
    for tokens in token_sets:
        for flags in (0, 1, 2, 4, 7):
            for existing in (False, True):
                for outcomes in outcome_sets:
                    alloc_size = len(tokens) * 16 + 16
                    for fail_alloc in (False, True):
                        used = rng.choice((0, 0x10, 0x40))
                        limit = used + alloc_size if fail_alloc else used + alloc_size + 1
                        scenarios.append((tokens, flags, existing, used, limit,
                                          bool(rng.getrandbits(1)), outcomes))
    for _ in range(180):
        tokens = [rng.choice((0, 1, 4, 9, 0x0B, 0x0D, 0x20)) for _ in range(rng.randrange(10))]
        flags = rng.getrandbits(3)
        outcomes = [(rng.randrange(2), 0, rng.choice((3, 4, 5, 6))) for _ in range(12)]
        scenarios.append((tokens, flags, bool(rng.getrandbits(1)), rng.randrange(0x80),
                          0x10000, bool(rng.getrandbits(1)), outcomes))

    for i, case in enumerate(scenarios):
        tokens, flags, existing, used, limit, tail, outcomes = case
        seed = 0xB1C78000 + i
        reference = execute(dol, elf, False, seed, tokens, flags, existing, used, limit, tail, outcomes)
        candidate = execute(dol, elf, True, seed, tokens, flags, existing, used, limit, tail, outcomes)
        if reference != candidate:
            raise AssertionError({"case": i, "tokens": tokens, "flags": flags,
                "existing": existing, "used": used, "limit": limit,
                "equal_parts": [reference[j] == candidate[j] for j in range(len(reference))],
                "trace": (reference[3], candidate[3])})

    tracked = [SOURCE, LINKER, Path(__file__), ROOT / "tools/ppc_harness.py",
               ROOT / "tools/dol.py", ROOT / "baserom.dol"]
    report = {"status": "passed", "name": NAME, "address": ADDRESS, "size": 588,
        "cases": len(scenarios), "dol_sha1": dol.sha1, "calls_compared": {NAME: len(scenarios)},
        "per_function_addresses": {NAME: ADDRESS},
        "dependencies": ["func_800B1AA8 and DOL memset execute identically in both runs; func_800B1BE0, func_800B1B50 and allocator error func_800B9E08 are intercepted with arguments, state, return/memory effects compared"],
        "scope": "Renderer command counting/allocation, linked deferred-list insertion, flag-filtered command dispatch, accepted-type checks, diagnostic selection, command iteration and state/result comparison. The command decoder/record builder and diagnostic internals are excluded.",
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/psr_renderer_cursor_parser_candidate.elf",
        "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(scenarios)} pristine-DOL renderer parser comparisons")


if __name__ == "__main__":
    main()
