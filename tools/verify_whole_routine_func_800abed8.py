"""Differentially verify the whole original routine func_800ABED8 (interrupt-guarded flag clear with MMIO mask) against the pristine DOL.

OSDisableInterrupts (0x8008B060) and OSRestoreInterrupts (0x8008B088) are intercepted; the disable returns a scripted interrupt
state and the restore records its argument. The bl sites are decoded from the DOL and asserted (0x800ABEE4, 0x800ABEFC,
0x800ABF28). The control block pointer at 0x802596A8 (through r13, base 0x802613A0) names a fixture block at 0x81130100 whose
+0xC word has bit 0x4 set in about half the cases. The MMIO page 0xCC000000 is mapped as plain memory so the 0xCC006828 mask is
observed. The return value, the control block, the MMIO word, the pointer global and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800ABED8"
START = 0x800ABED8
DISABLE, RESTORE = 0x8008B060, 0x8008B088
CALLS = {0x800ABEE4: DISABLE, 0x800ABEFC: RESTORE, 0x800ABF28: RESTORE}
R13 = 0x802613A0
POINTER = 0x802596A8
BLOCK, BLOCK_SIZE = 0x81130100, 0x40
MMIO_PAGE, MMIO_SIZE, MMIO_WORD = 0xCC000000, 0x10000, 0xCC006828
REPORT = ROOT / "build/research/whole-routine-func-800abed8-verification.json"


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
    for site, target in CALLS.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    for machine in (original, candidate):
        machine.cpu.mem_map(MMIO_PAGE, MMIO_SIZE)
    state = {"events": [], "interrupts": 0}

    def hook(cpu, address, size, data):
        if address == DISABLE:
            state["events"].append(("disable",))
            cpu.reg_write(UC_PPC_REG_3, state["interrupts"])
        elif address == RESTORE:
            state["events"].append(("restore", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xABED8)
    cases = []
    for _ in range(96):
        bit_set = rng.random() < 0.5
        cases.append((bit_set, rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    def run(machine, start, bit_set, interrupts, mmio, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["interrupts"] = interrupts
        block = bytearray(local.getrandbits(8) for _ in range(BLOCK_SIZE))
        flags = (local.getrandbits(32) | 0x4) if bit_set else (local.getrandbits(32) & ~0x4)
        block[0xC:0x10] = flags.to_bytes(4, "big")
        cpu.mem_write(BLOCK, bytes(block))
        cpu.mem_write(POINTER, BLOCK.to_bytes(4, "big"))
        cpu.mem_write(MMIO_WORD, mmio.to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]),
            bytes(cpu.mem_read(BLOCK, BLOCK_SIZE)), bytes(cpu.mem_read(MMIO_WORD, 4)),
            bytes(cpu.mem_read(POINTER, 4)))

    returns = {0: 0, 1: 0}
    for index_case, (bit_set, interrupts, mmio, seed) in enumerate(cases):
        expected = run(original, START, bit_set, interrupts, mmio, seed)
        actual = run(candidate, candidate.symbols[NAME], bit_set, interrupts, mmio, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "bit_set": bit_set, "expected": expected[0], "actual": actual[0]})
        returns[expected[0]] = returns.get(expected[0], 0) + 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800ABED8: 96 cases with the control block's bit 0x4 set or clear, random interrupt states and MMIO words. OSDisableInterrupts and OSRestoreInterrupts are intercepted with the restore argument compared. The 0xCC006828 MMIO word is mapped as plain memory. The return value, the control block, the MMIO word, the pointer global and the recorded calls are compared in full. Return counts: " + json.dumps({str(k): v for k, v in sorted(returns.items())}) + ".",
        "dependencies": [
            {"name": "OSDisableInterrupts", "address": hex(DISABLE), "treatment": "decoded from DOL bl at 0x800ABEE4; intercepted; returns scripted state"},
            {"name": "OSRestoreInterrupts", "address": hex(RESTORE), "treatment": "decoded from DOL bl at 0x800ABEFC and 0x800ABF28; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800abed8.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800ABED8 whole-routine comparisons; returns {dict(sorted(returns.items()))}")


if __name__ == "__main__":
    main()
