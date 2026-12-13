"""Verify the post-loop frontend stream-volume selector ramp."""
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

NAME = "FrontendWidgetStreamVolumeRampPath"
START, END = 0x800CFCA8, 0x800CFD10
SDA_BASE = 0x802613A0
TARGET_GLOBAL, CURRENT_GLOBAL = 0x80259E9C, 0x80259E98
TABLE = 0x81332000
CAPTURE = 0x81333000
REPORT = ROOT / "build/research/frontend-widget-stream-volume-ramp-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, target, current, table_bytes):
    cpu = machine.cpu
    for reg in range(32):
        cpu.reg_write(UC_PPC_REG_0 + reg, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
    cpu.reg_write(UC_PPC_REG_31, TABLE)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.mem_write(TARGET_GLOBAL, struct.pack(">I", target & 0xFFFFFFFF))
    cpu.mem_write(CURRENT_GLOBAL, struct.pack(">I", current & 0xFFFFFFFF))
    cpu.mem_write(TABLE, table_bytes)
    cpu.mem_write(STACK + 0xBC, struct.pack(">I", 0x81700000))
    cpu.mem_write(STACK + 0xC4, struct.pack(">I", STOP))
    cpu.mem_write(CAPTURE, bytes(16))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "frontend_record_paths")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    calls = []
    reached = {"end": False}

    def hook(cpu, address, _size, _user_data):
        if address in (0x8009AE2C, 0x8009AE58):
            calls.append((address, cpu.reg_read(UC_PPC_REG_3) & 0xFF))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        elif address == END:
            reached["end"] = True
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, hook)
    pairs = [(target, current) for target in range(64) for current in range(64)]
    rng = random.Random(0xCFCA8)
    pairs += [(rng.randrange(64), rng.randrange(64)) for _ in range(1024)]
    for n, (target, current) in enumerate(pairs):
        table = bytearray(0xC00)
        for i in range(64):
            table[0xB8C + i] = (i * 37 + n * 13) & 0xFF
        setup(original, target, current, bytes(table))
        calls.clear()
        reached["end"] = False
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=128)
        if not reached["end"]:
            raise AssertionError((n, target, current, "DOL failed to reach join"))
        expected = (struct.unpack(">I", original.cpu.mem_read(CURRENT_GLOBAL, 4))[0], list(calls))

        setup(candidate, target, current, bytes(table))
        route = candidate.call(NAME, target, current, TABLE, CAPTURE)
        raw = candidate.cpu.mem_read(CAPTURE, 16)
        state, count, left, right = struct.unpack(">4I", raw)
        actual_calls = ([(0x8009AE2C, left & 0xFF), (0x8009AE58, right & 0xFF)]
                        if count == 2 else [])
        if route != END or (state, actual_calls) != expected:
            raise AssertionError((n, target, current, hex(route), expected,
                                  state, count, actual_calls))

    source_paths = {
        "baserom.dol": ROOT / "baserom.dol",
        "research/frontend_record_paths.cpp": ROOT / "research/frontend_record_paths.cpp",
        "research/frontend_record_paths.ld": ROOT / "research/frontend_record_paths.ld",
        "tools/verify_frontend_stream_volume_ramp.py": Path(__file__),
    }
    report = {
        "status": "passed", "candidate_symbol": NAME, "dol_sha1": dol.sha1,
        "source_sha256": {name: sha(path) for name, path in source_paths.items()},
        "elf_path": "build/research/frontend_record_paths.elf",
        "elf_sha256": sha(elf), "cases": len(pairs),
        "scope": f"{len(pairs)} pristine-DOL comparisons of signed target/current volume-selector comparisons, one-step global adjustment, and ordered left/right AI volume arguments through 0x{END:08X}; parent callback loop remains outside scope",
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(pairs), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
