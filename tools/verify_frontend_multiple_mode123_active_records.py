"""Verify whole callback routines with multiple active mode-1/2/3 records."""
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

NAMES = {1: "FrontendWidgetOneMode1ActiveRecordPath", 2: "FrontendWidgetOneMode1ActiveRecordPath", 3: "FrontendWidgetOneMode3ActiveRecordPath"}
START, END = 0x800CECA8, 0x800CFD24
RECORDS, DEST, OUT = 0x80243580, 0x81340000, 0x81E11000
LOOKUP, STREAM = 0x8018E3D0, 0x8018E3D0
SDA_BASE = 0x802613A0
TARGET_GLOBAL, CURRENT_GLOBAL, MODE_GLOBAL = 0x80259E9C, 0x80259E98, 0x80259EA0
AI_LEFT, AI_RIGHT = 0x8009AE2C, 0x8009AE58
REPORT = ROOT / "build/research/frontend-widget-multiple-mode123-active-records-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(n, active_slots, flags_by_slot, target, current, alias):
    rng = random.Random(0xCA0 + n)
    table = bytearray(rng.getrandbits(8) for _ in range(64 * 0x60))
    for slot in range(64):
        table[slot * 0x60:slot * 0x60 + 4] = bytes(4)
    buffers = {}
    for slot in active_slots:
        pos = slot * 0x60
        destination = DEST if alias else DEST + slot * 0x200
        table[pos:pos + 4] = struct.pack(">I", destination)
        table[pos + 4:pos + 8] = struct.pack(">I", (flags_by_slot[slot] | 0x40000000) & 0xFFFFFFFF)
        buffers[destination] = bytes(rng.getrandbits(8) for _ in range(0x200))
    return bytes(table), buffers, target, current


def setup(machine, table, buffers, target, current, mode):
    cpu = machine.cpu
    for reg in range(32):
        cpu.reg_write(UC_PPC_REG_0 + reg, 0)
    cpu.mem_write(RECORDS, table)
    for address, contents in buffers.items():
        cpu.mem_write(address, contents)
    cpu.mem_write(OUT, bytes(16))
    cpu.mem_write(TARGET_GLOBAL, struct.pack(">I", target & 0xFFFFFFFF))
    cpu.mem_write(CURRENT_GLOBAL, struct.pack(">I", current & 0xFFFFFFFF))
    cpu.mem_write(MODE_GLOBAL, struct.pack(">I", mode))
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
    candidate = PowerPCMachine(dol, {name: (0, "gpr") for name in set(NAMES.values())}, elf=elf)
    calls = []

    def hook(cpu, address, _size, _user_data):
        if address in (AI_LEFT, AI_RIGHT):
            calls.append((address, cpu.reg_read(UC_PPC_REG_3) & 0xFF))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    original.cpu.hook_add(UC_HOOK_CODE, hook)
    rng = random.Random(0xCED01)
    cases = []
    # Cover different loop positions, branch flags, active counts, and aliasing.
    patterns = [([0, 63], False), ([0, 1, 32, 63], False),
                ([4, 19, 40, 59], True), (list(range(8)), False),
                (list(range(8)), True), (list(range(64)), False),
                (list(range(64)), True)]
    for mode in (1, 2, 3):
        for slots, alias in patterns:
            for _ in range(24 if len(slots) < 64 else 8):
                flags = {slot: rng.getrandbits(32) & 0xB0000003 for slot in slots}
                cases.append((mode, slots, flags, rng.randrange(64), rng.randrange(64), alias))
        cases += [(mode, [0, 63], {0: 0, 63: 0}, t, c, False)
                  for t, c in ((0, 0), (63, 0), (0, 63), (63, 63))]

    for n, (mode, slots, flags, target, current, alias) in enumerate(cases):
        table, buffers, target, current = fixture(n, slots, flags, target, current, alias)
        setup(original, table, buffers, target, current, mode)
        calls.clear()
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=200000)
        if original.cpu.reg_read(UC_PPC_REG_1) != STACK:
            raise AssertionError((n, "DOL failed to restore stack"))
        expected = (bytes(original.cpu.mem_read(RECORDS, 64 * 0x60)),
                    {address: bytes(original.cpu.mem_read(address, 0x200)) for address in buffers},
                    struct.unpack(">I", original.cpu.mem_read(CURRENT_GLOBAL, 4))[0],
                    list(calls), original.cpu.reg_read(UC_PPC_REG_31))

        setup(candidate, table, buffers, target, current, mode)
        route = candidate.call(NAMES[mode], RECORDS, LOOKUP, mode, 0x10000,
                               target, current, STREAM, OUT)
        state, count, left, right = struct.unpack(">4I", candidate.cpu.mem_read(OUT, 16))
        actual_calls = ([(AI_LEFT, left & 0xFF), (AI_RIGHT, right & 0xFF)]
                        if count == 2 else [])
        actual = (bytes(candidate.cpu.mem_read(RECORDS, 64 * 0x60)),
                  {address: bytes(candidate.cpu.mem_read(address, 0x200)) for address in buffers},
                  state, actual_calls, 0x81234560)
        if route != END or actual != expected:
            raise AssertionError((n, mode, slots, alias, hex(route), expected[2:], actual[2:]))

    paths = {
        "baserom.dol": ROOT / "baserom.dol",
        "research/frontend_record_paths.cpp": ROOT / "research/frontend_record_paths.cpp",
        "research/frontend_record_paths.ld": ROOT / "research/frontend_record_paths.ld",
        "tools/verify_frontend_multiple_mode123_active_records.py": Path(__file__),
    }
    report = {
        "status": "passed", "candidate_symbols": sorted(set(NAMES.values())), "dol_sha1": dol.sha1,
        "source_sha256": {name: sha(path) for name, path in paths.items()},
        "elf_path": "build/research/frontend_record_paths.elf",
        "elf_sha256": sha(elf), "cases": len(cases),
        "scope": f"{len(cases)} whole-routine pristine-DOL comparisons with simultaneous active records under global modes 1, 2, and 3 at varied slots (2, 4, 8, or 64), distinct and aliased consumer buffers, full callback table and destination-buffer checks, global volume selector, ordered stereo calls, stack, and saved r31; mode-specific scenario path evidence only",
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
