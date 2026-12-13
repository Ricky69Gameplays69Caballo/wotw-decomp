"""Differentially verify the complete 64-slot all-inactive callback path."""
import hashlib
import json
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_31,
    UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, compile_cpp, load_default_tools

NAME = "FrontendWidgetAllInactive64SlotPath"
START, END = 0x800CECA8, 0x800CFD24
RECORDS, STREAM_TABLE, OUT = 0x80243580, 0x8018E3D0, 0x81E11000
SDA_BASE = 0x802613A0
TARGET_GLOBAL, CURRENT_GLOBAL = 0x80259E9C, 0x80259E98
AI_LEFT, AI_RIGHT = 0x8009AE2C, 0x8009AE58
REPORT = ROOT / "build/research/frontend-widget-all-inactive-loop-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, target, current):
    cpu = machine.cpu
    for reg in range(32):
        cpu.reg_write(UC_PPC_REG_0 + reg, 0)
    cpu.mem_write(RECORDS, bytes(64 * 0x60))
    cpu.mem_write(TARGET_GLOBAL, struct.pack(">I", target & 0xFFFFFFFF))
    cpu.mem_write(CURRENT_GLOBAL, struct.pack(">I", current & 0xFFFFFFFF))
    cpu.mem_write(OUT, bytes(16))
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
    pairs = [(target, current) for target in range(64) for current in range(64)]
    for i, (target, current) in enumerate(pairs):
        setup(original, target, current)
        calls.clear()
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=16000)
        if original.cpu.reg_read(UC_PPC_REG_1) != STACK:
            raise AssertionError((i, "DOL did not return with restored stack"))
        expected = (
            struct.unpack(">I", original.cpu.mem_read(CURRENT_GLOBAL, 4))[0],
            list(calls),
            bytes(original.cpu.mem_read(RECORDS, 64 * 0x60)),
            original.cpu.reg_read(UC_PPC_REG_31),
        )

        setup(candidate, target, current)
        route = candidate.call(NAME, RECORDS, target, current, STREAM_TABLE, OUT)
        state, count, left, right = struct.unpack(">4I", candidate.cpu.mem_read(OUT, 16))
        actual_calls = ([(AI_LEFT, left & 0xFF), (AI_RIGHT, right & 0xFF)]
                        if count == 2 else [])
        actual = (state, actual_calls,
                  bytes(candidate.cpu.mem_read(RECORDS, 64 * 0x60)),
                  0x81234560)
        if route != END or actual != expected:
            raise AssertionError((i, target, current, hex(route),
                                  expected[:2], actual[:2],
                                  expected[3], actual[3]))

    paths = {
        "baserom.dol": ROOT / "baserom.dol",
        "research/frontend_record_paths.cpp": ROOT / "research/frontend_record_paths.cpp",
        "research/frontend_record_paths.ld": ROOT / "research/frontend_record_paths.ld",
        "tools/verify_frontend_all_inactive_loop.py": Path(__file__),
    }
    report = {
        "status": "passed", "candidate_symbol": NAME, "dol_sha1": dol.sha1,
        "source_sha256": {name: sha(path) for name, path in paths.items()},
        "elf_path": "build/research/frontend_record_paths.elf",
        "elf_sha256": sha(elf), "cases": len(pairs),
        "scope": f"{len(pairs)} whole-routine pristine-DOL comparisons from 0x{START:08X} through return at 0x{END:08X}, for all 64 callback slots inactive; checks every record byte remains unchanged, global current selector, ordered stereo AI call arguments, stack restoration, and saved r31",
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(pairs), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
