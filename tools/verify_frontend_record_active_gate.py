"""Verify the active/inactive callback-record gate against pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_CTR, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, compile_cpp, load_default_tools

NAME = "FrontendWidgetRecordActiveGatePath"
START, ACTIVE, INACTIVE = 0x800CECDC, 0x800CECF0, 0x800CFCA0
SELF, OUT = 0x81330000, 0x81E11000
REPORT = ROOT / "build/research/frontend-widget-record-active-gate-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "frontend_record_paths")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    joined = {"target": None, "registers": None}

    def hook(cpu, address, _size, _user_data):
        if address in (ACTIVE, INACTIVE):
            joined["target"] = address
            joined["registers"] = tuple(cpu.reg_read(reg) for reg in (
                UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6,
                UC_PPC_REG_7, UC_PPC_REG_CTR))
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, hook)
    rng = random.Random(0xCECDC)
    pointers = [0, 1, 0xFFFFFFFF, 0x80000000, 0x81234560]
    pointers += [rng.getrandbits(32) for _ in range(2048)]
    comparisons = 0
    for i, pointer in enumerate(pointers):
        record = SELF + ((i % 128) * 0x100)
        ctr = rng.getrandbits(32)
        cpu = original.cpu
        for reg in range(32):
            cpu.reg_write(UC_PPC_REG_0 + reg, 0)
        cpu.mem_write(record, bytes(0x80))
        cpu.mem_write(record, struct.pack(">I", pointer))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_4, record)
        cpu.reg_write(UC_PPC_REG_5, 0xAAAAAAAA)
        cpu.reg_write(UC_PPC_REG_6, 0xBBBBBBBB)
        cpu.reg_write(UC_PPC_REG_7, 0xCCCCCCCC)
        cpu.reg_write(UC_PPC_REG_CTR, ctr)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        joined.update(target=None, registers=None)
        cpu.ctl_flush_tb()
        cpu.emu_start(START, STOP, count=32)
        if joined["target"] is None:
            raise AssertionError((i, hex(pointer), "DOL missed gate join"))
        expected = (joined["target"], joined["registers"])

        cap = candidate.cpu
        for reg in range(32):
            cap.reg_write(UC_PPC_REG_0 + reg, 0)
        cap.mem_write(OUT, bytes(20))
        route = candidate.call(NAME, record, pointer, ctr, OUT)
        captured = struct.unpack(">5I", cap.mem_read(OUT, 20))
        actual = (route, captured)
        if actual != expected:
            raise AssertionError((i, hex(pointer), hex(ctr), expected, actual))
        comparisons += 1

    paths = {
        "baserom.dol": ROOT / "baserom.dol",
        "research/frontend_record_paths.cpp": ROOT / "research/frontend_record_paths.cpp",
        "research/frontend_record_paths.ld": ROOT / "research/frontend_record_paths.ld",
        "tools/verify_frontend_record_active_gate.py": Path(__file__),
    }
    report = {
        "status": "passed", "candidate_symbol": NAME, "dol_sha1": dol.sha1,
        "source_sha256": {name: sha(path) for name, path in paths.items()},
        "elf_path": "build/research/frontend_record_paths.elf",
        "elf_sha256": sha(elf), "cases": comparisons,
        "scope": f"{comparisons} pristine-DOL comparisons from 0x{START:08X} to active/inactive targets; compares record cursor, loaded pointer, initialized r6/r7, and preserved CTR",
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": comparisons, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
