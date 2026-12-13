"""Verify the flag-selected mode-0 frontend sample triplet against the DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, compile_cpp, load_default_tools

NAME = "FrontendWidgetMode0FlaggedSamplesPath"
START = 0x800CF068
FALSE_END = 0x800CF130
TRUE_END = 0x800CF9A4
SELF = 0x81330000
TABLE = 0x8018E3D0
REPORT = ROOT / "build/research/frontend-widget-mode0-flagged-samples-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, n, flags, fields):
    cpu = machine.cpu
    for reg in range(32):
        cpu.reg_write(UC_PPC_REG_0 + reg, 0)
    rng = random.Random(0xCF068 + n)
    record = bytearray(rng.getrandbits(8) for _ in range(0x80))
    record[4:8] = struct.pack(">I", flags & 0xFFFFFFFF)
    for offset, value in fields.items():
        record[offset:offset + 4] = struct.pack(">I", value & 0xFFFFFFFF)
    cpu.mem_write(SELF, bytes(record))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_3, 0x10000)
    cpu.reg_write(UC_PPC_REG_4, SELF)
    cpu.reg_write(UC_PPC_REG_31, TABLE)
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
    reached = {"end": None}

    def stop(cpu, address, _size, _user_data):
        if address in (FALSE_END, TRUE_END):
            reached["end"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop, begin=FALSE_END, end=FALSE_END)
    original.cpu.hook_add(UC_HOOK_CODE, stop, begin=TRUE_END, end=TRUE_END)
    boundaries = [0x80000000, 0xFFFFFC77, 0xFFFFFC78, 0xFFFFFC79,
                  0xFFFFFFFF, 0, 1, 58, 59, 60, 61, 0x7FFFFFFF]
    tails = [0, 29, 30, 31, 0x80000000, 0xFFFFFFFF]
    cases = []
    for flags in (0, 2, 0xFFFFFFFD, 0xFFFFFFFF):
        for axis in boundaries:
            for offset in boundaries:
                for tail in tails:
                    cases.append((flags, {0x10: axis, 0x28: offset,
                                          0x2C: tail, 0x1C: 0x13579BDF}))
    rng = random.Random(0xCF130)
    for _ in range(4096):
        cases.append((rng.getrandbits(32), {
            0x10: rng.getrandbits(32),
            0x28: rng.getrandbits(32),
            0x2C: rng.getrandbits(32),
            0x1C: rng.getrandbits(32),
        }))

    for n, (flags, fields) in enumerate(cases):
        setup(original, n, flags, fields)
        reached["end"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=128)
        expected_end = TRUE_END if flags & 2 else FALSE_END
        if reached["end"] != expected_end:
            raise AssertionError((n, hex(flags), fields, "original did not reach boundary"))
        expected = bytes(original.cpu.mem_read(SELF, 0x80))

        setup(candidate, n, flags, fields)
        returned = candidate.call(NAME, SELF, TABLE, 0x10000)
        actual = bytes(candidate.cpu.mem_read(SELF, 0x80))
        if returned != expected_end or actual != expected:
            diffs = [(i, a, b) for i, (a, b) in enumerate(zip(expected, actual)) if a != b]
            raise AssertionError((n, hex(flags), fields, hex(returned), diffs[:12]))

    source = ROOT / "research/frontend_record_paths.cpp"
    link = ROOT / "research/frontend_record_paths.ld"
    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "cases": len(cases),
        "source_sha256": {
            "baserom.dol": sha(ROOT / "baserom.dol"),
            "research/frontend_record_paths.cpp": sha(source),
            "research/frontend_record_paths.ld": sha(link),
            "tools/verify_frontend_widget_mode0_flagged_samples.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/frontend_record_paths.elf",
        "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": (f"{len(cases)} pristine-DOL cases from 0x{START:08X}; checks "
                  f"the bit-1 clear exit 0x{FALSE_END:08X} and set exit "
                  f"0x{TRUE_END:08X}, sample writes, clamp/table boundaries, "
                  "wrapping, and random records."),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
