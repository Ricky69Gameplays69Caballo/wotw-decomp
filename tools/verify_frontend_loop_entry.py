"""Verify func_800CECA8's stack/register loop-entry setup."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, compile_cpp, load_default_tools
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_31, UC_PPC_REG_CTR, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC,
)
from unicorn import UC_HOOK_CODE

NAME = "FrontendWidgetLoopEntryPath"
START, END = 0x800CECA8, 0x800CECDC
OUT = 0x81E11000
REPORT = ROOT / "build/research/frontend-widget-loop-entry-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, stack_pointer, lr, saved_r31):
    cpu = machine.cpu
    for reg in range(32):
        cpu.reg_write(UC_PPC_REG_0 + reg, 0)
    cpu.mem_write(stack_pointer - 0x200, bytes([0xA5]) * 0x500)
    cpu.mem_write(OUT, bytes(40))
    cpu.reg_write(UC_PPC_REG_1, stack_pointer)
    cpu.reg_write(UC_PPC_REG_31, saved_r31)
    cpu.reg_write(UC_PPC_REG_LR, lr)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "frontend_record_paths")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    end_state = {"registers": None}

    def hook(cpu, address, _size, _user_data):
        if address == END:
            end_state["registers"] = tuple(cpu.reg_read(reg) for reg in (
                UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                UC_PPC_REG_31, UC_PPC_REG_CTR))
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, hook, begin=END, end=END)
    rng = random.Random(0xCECA8)
    cases = [(STACK + rng.randrange(-0x800, 0x801, 0x10),
              rng.getrandbits(32), rng.getrandbits(32)) for _ in range(512)]
    comparisons = 0
    for i, (sp, lr, saved_r31) in enumerate(cases):
        setup(original, sp, lr, saved_r31)
        end_state["registers"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=64)
        if end_state["registers"] is None:
            raise AssertionError((i, "DOL did not reach loop header"))
        expected_regs = end_state["registers"]
        expected_stores = (bytes(original.cpu.mem_read(sp + 4, 4)),
                           bytes(original.cpu.mem_read((sp - 0xC0) + 0xBC, 4)))

        setup(candidate, sp, lr, saved_r31)
        route = candidate.call(NAME, sp, lr, saved_r31, OUT)
        state = struct.unpack(">10I", candidate.cpu.mem_read(OUT, 40))
        actual_regs = (state[1], state[0], state[2], state[3], state[4], state[5])
        actual_stores = (struct.pack(">I", state[7]), struct.pack(">I", state[9]))
        if route != END or actual_regs != expected_regs or actual_stores != expected_stores or state[6] != sp + 4 or state[8] != sp - 4:
            raise AssertionError((i, hex(route), expected_regs, actual_regs,
                                  expected_stores, actual_stores, state))
        comparisons += 1

    paths = {
        "baserom.dol": ROOT / "baserom.dol",
        "research/frontend_record_paths.cpp": ROOT / "research/frontend_record_paths.cpp",
        "research/frontend_record_paths.ld": ROOT / "research/frontend_record_paths.ld",
        "tools/verify_frontend_loop_entry.py": Path(__file__),
    }
    report = {
        "status": "passed", "candidate_symbol": NAME, "dol_sha1": dol.sha1,
        "source_sha256": {name: sha(path) for name, path in paths.items()},
        "elf_path": "build/research/frontend_record_paths.elf",
        "elf_sha256": sha(elf), "cases": comparisons,
        "scope": f"{comparisons} pristine-DOL comparisons from 0x{START:08X} to loop header 0x{END:08X}; checks CTR=64, cursor/table/constants, 0xC0-byte stack allocation, LR/r31 saves, and resulting registers",
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": comparisons, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
