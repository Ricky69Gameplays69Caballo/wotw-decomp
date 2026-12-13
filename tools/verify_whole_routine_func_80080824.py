"""Differentially verify the whole original routine func_80080824 (interrupt-protected handler install and MMIO bit
update) against the pristine DOL.

The hardware page at 0xCC000000 is mapped as ordinary memory in both executions; the bit operations are compared as
memory effects only, and their hardware behavior is not modeled.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_80080824"
START = 0x80080824
DISABLE_CALL, SET_HANDLER_CALL, UNMASK_CALL, RESTORE_CALL = 0x80080834, 0x80080848, 0x80080854, 0x8008087C
DISABLE, SET_HANDLER, UNMASK, RESTORE = 0x8008B060, 0x8008B0AC, 0x8008B4B0, 0x8008B088
HANDLER = 0x800806E8
HW_BASE, HW_SIZE = 0xCC000000, 0x10000
WORD = 0xCC006828
REPORT = ROOT / "build/research/whole-routine-func-80080824-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def branch_target(dol, address):
    word = struct.unpack(">I", dol.read(address, 4))[0]
    if (word >> 26) != 18 or (word & 3) != 1:
        raise AssertionError(f"not a bl at {address:#x}")
    offset = word & 0x03FFFFFC
    if offset & 0x02000000:
        offset -= 0x04000000
    return (address + offset) & 0xFFFFFFFF


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    sites = (DISABLE_CALL, SET_HANDLER_CALL, UNMASK_CALL, RESTORE_CALL)
    targets = [branch_target(dol, a) for a in sites]
    if targets != [DISABLE, SET_HANDLER, UNMASK, RESTORE]:
        raise AssertionError({"call targets": [hex(t) for t in targets]})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    for machine in (original, candidate):
        machine.cpu.mem_map(HW_BASE, HW_SIZE)
    state = {"previous": 0, "events": []}

    def hook(cpu, address, size, data):
        if address == DISABLE:
            cpu.reg_write(UC_PPC_REG_0 + 3, state["previous"] & 0xFFFFFFFF)
            state["events"].append(("disable",))
        elif address == SET_HANDLER:
            state["events"].append(("set_handler", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == UNMASK:
            state["events"].append(("unmask", cpu.reg_read(UC_PPC_REG_3)))
        elif address == RESTORE:
            state["events"].append(("restore", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x80824)
    previous_values = [0, 1, 0x2000, 0x8000, 0xFFFFFFFF, rng.getrandbits(32)]
    word_values = [0, 0x4, 0x8, 0xC, 0xFFFFFFFF, 0xFFFFFFFB, rng.getrandbits(32)]
    cases = [(p, w) for p in previous_values for w in word_values]
    cases += [(rng.getrandbits(32), rng.getrandbits(32)) for _ in range(256)]

    def run(machine, start, previous, word):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(WORD, struct.pack(">I", word))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["previous"] = previous
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        final_word = struct.unpack(">I", bytes(cpu.mem_read(WORD, 4)))[0]
        return (list(state["events"]), final_word)

    for previous, word in cases:
        expected = run(original, START, previous, word)
        actual = run(candidate, candidate.symbols[NAME], previous, word)
        if actual != expected:
            raise AssertionError({"case": [previous, word], "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_80080824: OSDisableInterrupts, __OSSetInterruptHandler (interrupt 0x10 with handler 0x800806E8), __OSUnmaskInterrupts (0x8000) and OSRestoreInterrupts are intercepted at their call boundaries with ordered event and argument comparison; the word at 0xCC006828 (mapped as ordinary memory in both executions) is compared after the set-bit-0x8 and clear-bit-0x4 updates. The hardware effects of these register writes are not modeled.",
        "dependencies": [
            {"name": "OSDisableInterrupts", "address": hex(DISABLE), "treatment": "decoded from the DOL bl at 0x80080834; intercepted; deterministic return value"},
            {"name": "__OSSetInterruptHandler", "address": hex(SET_HANDLER), "treatment": "decoded from the DOL bl at 0x80080848; intercepted; arguments compared (0x10, 0x800806E8)"},
            {"name": "__OSUnmaskInterrupts", "address": hex(UNMASK), "treatment": "decoded from the DOL bl at 0x80080854; intercepted; argument compared (0x8000)"},
            {"name": "OSRestoreInterrupts", "address": hex(RESTORE), "treatment": "decoded from the DOL bl at 0x8008087C; intercepted; argument compared to the disable return"},
            {"name": "hardware page 0xCC000000", "address": hex(HW_BASE), "treatment": "mapped as ordinary memory in both executions; the word at 0xCC006828 compared as memory only"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_80080824.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_80080824 whole-routine comparisons")


if __name__ == "__main__":
    main()
