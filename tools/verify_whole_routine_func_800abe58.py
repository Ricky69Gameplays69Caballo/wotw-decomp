"""Differentially verify the whole original routine func_800ABE58 (guarded interrupt-protected MMIO update) against the
pristine DOL.

OSDisableInterrupts returns a fixed value (the verifier's scripted value, the same in both runs); OSRestoreInterrupts is
intercepted and its argument recorded. The object pointer global (0x802596A8, read through r13), the object block and
the MMIO word at 0xCC006828 (page mapped as ordinary memory) are compared. MMIO hardware behavior is not modeled.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800ABE58"
START = 0x800ABE58
CALLS = {0x800ABE6C: 0x8008B060, 0x800ABE84: 0x8008B088, 0x800ABEBC: 0x8008B088}
DISABLE, RESTORE = 0x8008B060, 0x8008B088
POINTER = 0x802596A8
R13 = 0x802613A0   # lwz r4, 0x8308(r13) reads 0x802596A8 (displacement -0x7CF8)
OBJECT, OBJECT_SIZE = 0x81080000, 0x20
HW_BASE, HW_SIZE = 0xCC000000, 0x10000
MMIO = 0xCC006828
REPORT = ROOT / "build/research/whole-routine-func-800abe58-verification.json"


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
        machine.cpu.mem_map(HW_BASE, HW_SIZE)
    state = {"events": [], "saved": 0}

    def hook(cpu, address, size, data):
        if address == DISABLE:
            cpu.reg_write(UC_PPC_REG_0 + 3, state["saved"] & 0xFFFFFFFF)
            state["events"].append(("disable",))
        elif address == RESTORE:
            state["events"].append(("restore", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xABE58)
    cases = []
    for _ in range(96):
        argument = rng.choice([0, 1, 0x1F, 0xFFFFFFFF, rng.getrandbits(32)])
        flag = rng.choice([0, 0x4, 0x8, 0x405, rng.getrandbits(32)])
        mmio = rng.getrandbits(32)
        saved = rng.getrandbits(32)
        seed = rng.getrandbits(32)
        cases.append((argument, flag, mmio, saved, seed))

    def run(machine, start, argument, flag, mmio, saved, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        obj = bytearray(local.getrandbits(8) for _ in range(OBJECT_SIZE))
        struct.pack_into(">I", obj, 0xC, flag)
        cpu.mem_write(OBJECT, bytes(obj))
        cpu.mem_write(POINTER, struct.pack(">I", OBJECT))
        cpu.mem_write(MMIO, struct.pack(">I", mmio))
        state["saved"] = saved
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_3, argument)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3), list(state["events"]), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)),
                bytes(cpu.mem_read(MMIO, 4)))

    for index, (argument, flag, mmio, saved, seed) in enumerate(cases):
        expected = run(original, START, argument, flag, mmio, saved, seed)
        actual = run(candidate, candidate.symbols[NAME], argument, flag, mmio, saved, seed)
        if actual != expected:
            raise AssertionError({"case": index, "argument": hex(argument), "flag": hex(flag),
                "expected": expected[:2], "actual": actual[:2]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800ABE58: 96 cases over argument values, object flag words (bit 0x4 set and clear), MMIO words and disable return values. OSDisableInterrupts (0x8008B060) returns a scripted value; OSRestoreInterrupts (0x8008B088) is intercepted with its argument compared. The return value, the object block, the MMIO word at 0xCC006828 (page mapped as ordinary memory; hardware effects not modeled) and the event order are compared.",
        "dependencies": [
            {"name": "OSDisableInterrupts", "address": hex(DISABLE), "treatment": "decoded from the DOL bl at 0x800ABE6C; intercepted; scripted return"},
            {"name": "OSRestoreInterrupts", "address": hex(RESTORE), "treatment": "decoded from the DOL bl at 0x800ABE84 and 0x800ABEBC; intercepted; argument compared"},
            {"name": "hardware page 0xCC000000", "address": hex(HW_BASE), "treatment": "mapped as ordinary memory; MMIO effects not modeled"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800abe58.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800ABE58 whole-routine comparisons")


if __name__ == "__main__":
    main()
