"""Verify a whole callback routine with one active mode-3 record."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13,
    UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, compile_cpp, load_default_tools

NAME = "FrontendWidgetOneMode3ActiveRecordPath"
START, END = 0x800CECA8, 0x800CFD24
RECORDS, DEST, OUT = 0x80243580, 0x81340000, 0x81E11000
LOOKUP, STREAM = 0x8018E3D0, 0x8018E3D0
SDA_BASE = 0x802613A0
TARGET_GLOBAL, CURRENT_GLOBAL, MODE_GLOBAL = 0x80259E9C, 0x80259E98, 0x80259EA0
AI_LEFT, AI_RIGHT = 0x8009AE2C, 0x8009AE58
REPORT = ROOT / "build/research/frontend-widget-one-mode3-active-record-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(n, index, flags, target, current):
    rng = random.Random(0xCA0 + n)
    table = bytearray(rng.getrandbits(8) for _ in range(64 * 0x60))
    for slot in range(64):
        table[slot * 0x60:slot * 0x60 + 4] = bytes(4)
    pos = index * 0x60
    table[pos:pos + 4] = struct.pack(">I", DEST)
    table[pos + 4:pos + 8] = struct.pack(">I", (flags | 0x40000000) & 0xFFFFFFFF)
    dest = bytearray(rng.getrandbits(8) for _ in range(0x200))
    return bytes(table), bytes(dest), target, current


def setup(machine, table, dest, target, current):
    cpu = machine.cpu
    for reg in range(32):
        cpu.reg_write(UC_PPC_REG_0 + reg, 0)
    cpu.mem_write(RECORDS, table)
    cpu.mem_write(DEST, dest)
    cpu.mem_write(OUT, bytes(16))
    cpu.mem_write(TARGET_GLOBAL, struct.pack(">I", target & 0xFFFFFFFF))
    cpu.mem_write(CURRENT_GLOBAL, struct.pack(">I", current & 0xFFFFFFFF))
    cpu.mem_write(MODE_GLOBAL, struct.pack(">I", 3))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
    cpu.reg_write(UC_PPC_REG_31, 0x81234560)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "frontend_record_paths")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    calls = []

    def hook(cpu, address, _size, _user_data):
        if address in (AI_LEFT, AI_RIGHT):
            calls.append((address, cpu.reg_read(UC_PPC_REG_3) & 0xFF))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    original.cpu.hook_add(UC_HOOK_CODE, hook)
    rng = random.Random(0xCED00)
    cases = []
    flag_options = (0, 1, 2, 3, 0x20000000, 0x10000000,
                    0x80000000, 0x30000000, 0x90000000, 0xB0000000)
    for index in range(64):
        for flags in flag_options:
            cases.append((index, flags, rng.randrange(64), rng.randrange(64)))
    cases += [(rng.randrange(64), rng.getrandbits(32) & 0xB0000003,
               rng.randrange(64), rng.randrange(64)) for _ in range(512)]

    for n, (index, flags, target, current) in enumerate(cases):
        table, dest, target, current = fixture(n, index, flags, target, current)
        setup(original, table, dest, target, current)
        calls.clear()
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=16000)
        if original.cpu.reg_read(UC_PPC_REG_1) != STACK:
            raise AssertionError((n, "DOL failed to restore stack"))
        expected = (
            bytes(original.cpu.mem_read(RECORDS, 64 * 0x60)),
            bytes(original.cpu.mem_read(DEST, 0x200)),
            struct.unpack(">I", original.cpu.mem_read(CURRENT_GLOBAL, 4))[0],
            list(calls), original.cpu.reg_read(UC_PPC_REG_31),
        )

        setup(candidate, table, dest, target, current)
        route = candidate.call(NAME, RECORDS, LOOKUP, 3, 0x10000,
                               target, current, STREAM, OUT)
        state, count, left, right = struct.unpack(">4I", candidate.cpu.mem_read(OUT, 16))
        actual_calls = ([(AI_LEFT, left & 0xFF), (AI_RIGHT, right & 0xFF)]
                        if count == 2 else [])
        actual = (
            bytes(candidate.cpu.mem_read(RECORDS, 64 * 0x60)),
            bytes(candidate.cpu.mem_read(DEST, 0x200)), state,
            actual_calls, 0x81234560,
        )
        if route != END or actual != expected:
            raise AssertionError((n, index, hex(flags), target, current,
                                  hex(route), expected[2:], actual[2:]))

    paths = {
        "baserom.dol": ROOT / "baserom.dol",
        "research/frontend_record_paths.cpp": ROOT / "research/frontend_record_paths.cpp",
        "research/frontend_record_paths.ld": ROOT / "research/frontend_record_paths.ld",
        "tools/verify_frontend_one_mode3_active_record.py": Path(__file__),
    }
    report = {
        "status": "passed", "candidate_symbol": NAME, "dol_sha1": dol.sha1,
        "source_sha256": {name: sha(path) for name, path in paths.items()},
        "elf_path": "build/research/frontend_record_paths.elf",
        "elf_sha256": sha(elf), "cases": len(cases),
        "scope": f"{len(cases)} whole-routine pristine-DOL comparisons from 0x{START:08X} through return at 0x{END:08X}; exactly one active mode-3 record at any of 64 slots, checking the full callback table, consumer buffer, global volume selector, ordered stereo calls, stack, and saved r31",
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()


