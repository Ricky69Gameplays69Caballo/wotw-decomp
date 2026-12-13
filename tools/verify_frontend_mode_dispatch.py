"""Verify callback-record mode dispatch against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_4, UC_PPC_REG_6,
    UC_PPC_REG_9, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, compile_cpp, load_default_tools

NAME = "FrontendWidgetModeDispatchPath"
START = 0x800CEDEC
TARGETS = {0x800CF9C0, 0x800CF640, 0x800CF9A4, 0x800CEE18, 0x800CF204}
SELF, OUT = 0x81330000, 0x81E11000
SDA_BASE, MODE_GLOBAL = 0x802613A0, 0x80259EA0
REPORT = ROOT / "build/research/frontend-widget-mode-dispatch-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, flags, mode, initial_r6):
    cpu = machine.cpu
    for reg in range(32):
        cpu.reg_write(UC_PPC_REG_0 + reg, 0)
    cpu.mem_write(SELF, bytes(0x80))
    cpu.mem_write(SELF + 4, struct.pack(">I", flags & 0xFFFFFFFF))
    cpu.mem_write(MODE_GLOBAL, struct.pack(">I", mode & 0xFFFFFFFF))
    cpu.mem_write(OUT, bytes(8))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_4, SELF)
    cpu.reg_write(UC_PPC_REG_6, initial_r6)
    cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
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
    reached = {"target": None, "r6": None, "r9": None}

    def hook(cpu, address, _size, _user_data):
        if address in TARGETS:
            reached["target"] = address
            reached["r6"] = cpu.reg_read(UC_PPC_REG_6)
            reached["r9"] = cpu.reg_read(UC_PPC_REG_9)
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, hook)
    modes = [-0x80000000, -904, -1, 0, 1, 2, 3, 4, 0x7FFFFFFF]
    cases = [(flags, mode) for flags in (0, 0x40000000, 0x80000000,
             0xC0000000, 0xFFFFFFFF) for mode in modes]
    for bit in range(32):
        cases.extend((1 << bit, mode) for mode in (0, 1, 2, 3, 4, -1))
    rng = random.Random(0xCEDF0)
    cases += [(rng.getrandbits(32), rng.choice(modes + [rng.randint(-100, 100)]))
              for _ in range(2048)]
    for i, (flags, mode) in enumerate(cases):
        initial_r6 = rng.getrandbits(32)
        setup(original, flags, mode, initial_r6)
        reached.update(target=None, r6=None, r9=None)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=64)
        if reached["target"] is None:
            raise AssertionError((i, hex(flags), mode, "DOL missed dispatch target"))
        expected = (reached["target"], reached["r6"], reached["r9"])

        setup(candidate, flags, mode, initial_r6)
        route = candidate.call(NAME, flags, mode, initial_r6, OUT)
        captured_flag, captured_r6 = struct.unpack(">2I", candidate.cpu.mem_read(OUT, 8))
        actual = (route, captured_r6, captured_flag)
        if actual != expected:
            raise AssertionError((i, hex(flags), mode, expected, actual,
                                  hex(captured_flag)))

    paths = {
        "baserom.dol": ROOT / "baserom.dol",
        "research/frontend_record_paths.cpp": ROOT / "research/frontend_record_paths.cpp",
        "research/frontend_record_paths.ld": ROOT / "research/frontend_record_paths.ld",
        "tools/verify_frontend_mode_dispatch.py": Path(__file__),
    }
    report = {
        "status": "passed", "candidate_symbol": NAME, "dol_sha1": dol.sha1,
        "source_sha256": {name: sha(path) for name, path in paths.items()},
        "elf_path": "build/research/frontend_record_paths.elf",
        "elf_sha256": sha(elf), "cases": len(cases),
        "scope": f"{len(cases)} pristine-DOL comparisons from 0x{START:08X} to each mode-dispatch join; covers the 0x40000000 record flag, signed mode boundaries, destination, and r6/r9 values at the join",
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
