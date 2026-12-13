"""Differentially verify the whole original routines func_800CCDA0 and func_800CCDF4 against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

ROUTINES = {"func_800CCDA0": 0x800CCDA0, "func_800CCDF4": 0x800CCDF4, "func_800CCB28": 0x800CCB28,
            "func_800CCF84": 0x800CCF84, "func_800CCC34": 0x800CCC34, "func_800CCBD0": 0x800CCBD0}
SOURCE = 0x81360000  # mapped source buffer for func_800CCF84 (its second argument is a pointer)
DISABLE_CALL, RESTORE_CALL = 0x800CCDBC, 0x800CCDD8
DISABLE, RESTORE = 0x8008B060, 0x8008B088
OBJECT = 0x81350000
REPORT = ROOT / "build/research/whole-routine-func-800cca-verification.json"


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


def setup(machine, name, object_bytes, value, r3_arg_obj):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(OBJECT, object_bytes)
    cpu.reg_write(UC_PPC_REG_3, r3_arg_obj)
    cpu.reg_write(UC_PPC_REG_4, value)
    cpu.reg_write(UC_PPC_REG_5, (value * 2654435761 + 12345) & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, DISABLE_CALL) != DISABLE or branch_target(dol, RESTORE_CALL) != RESTORE:
        raise AssertionError("interrupt call target mismatch")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    originals = {n: PowerPCMachine(dol, {f"original_{n}": (a, "gpr")}) for n, a in ROUTINES.items()}
    candidates = PowerPCMachine(dol, {n: (0, None) for n in ROUTINES}, elf=elf)
    state = {"previous": 0, "events": []}

    def hook_calls(cpu, address, size, data):
        if address == DISABLE:
            cpu.reg_write(UC_PPC_REG_0 + 3, state["previous"] & 0xFFFFFFFF)
            state["events"].append(("disable",))
        elif address == RESTORE:
            state["events"].append(("restore", cpu.reg_read(UC_PPC_REG_0 + 3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in list(originals.values()) + [candidates]:
        m.cpu.hook_add(UC_HOOK_CODE, hook_calls)

    rng = random.Random(0xCCDA0)
    values = [0, 1, 0x0001FFFF, 0x80008000, 0xFFFFFFFF, 0x00010000, rng.getrandbits(32)]
    previous_values = [0, 1, 0xFFFFFFFF, rng.getrandbits(32)]
    cases = []
    for name in ROUTINES:
        for v in values:
            for p in previous_values:
                cases.append((name, v, p, rng.getrandbits(32)))
        for _ in range(256):
            cases.append((name, rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    counts = {n: 0 for n in ROUTINES}
    for name, value, previous, seed in cases:
        rng2 = random.Random(seed)
        object_bytes = bytes(rng2.getrandbits(8) for _ in range(0x200))
        state["previous"] = previous
        state["events"] = []
        original = originals[name]
        arg = SOURCE if name == "func_800CCF84" else value
        if name == "func_800CCF84":
            original.cpu.mem_write(SOURCE, object_bytes[:6])
            candidates.cpu.mem_write(SOURCE, object_bytes[:6])
        setup(original, name, object_bytes, arg, OBJECT)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(ROUTINES[name], STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"routine": name, "reason": "original did not return"})
        expected_events = list(state["events"])
        expected_obj = bytes(original.cpu.mem_read(OBJECT, 0x200))

        state["events"] = []
        setup(candidates, name, object_bytes, arg, OBJECT)
        candidates.cpu.emu_start(candidates.symbols[name], STOP, count=100000)
        actual_events = list(state["events"])
        actual_obj = bytes(candidates.cpu.mem_read(OBJECT, 0x200))
        if actual_events != expected_events or actual_obj != expected_obj:
            raise AssertionError({"routine": name, "value": hex(value), "previous": hex(previous),
                                  "events": [expected_events, actual_events],
                                  "object_equal": actual_obj == expected_obj})
        counts[name] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {n: counts[n] for n in ROUTINES},
        "dol_sha1": dol.sha1, "address": {n: hex(a) for n, a in ROUTINES.items()}, "routes": ["return via LR"],
        "scope": "Whole-routine differential checks of func_800CCDA0 and func_800CCDF4: each disables interrupts (0x8008B060), writes two halfwords and sets one flag bit in a 0x200-byte object block (compared in full), then restores the interrupt state (0x8008B088) with the disable return value. Event sequences are compared.",
        "dependencies": [
            {"name": "OSDisableInterrupts", "address": hex(DISABLE), "treatment": "decoded from the DOL bl at 0x800CCDBC (and 0x800CCE10); intercepted; deterministic return value"},
            {"name": "OSRestoreInterrupts", "address": hex(RESTORE), "treatment": "decoded from the DOL bl at 0x800CCDD8 (and 0x800CCE2C); intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800cca.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {sum(counts.values())} pristine-DOL func_800CCDA0/func_800CCDF4 whole-routine comparisons")


if __name__ == "__main__":
    main()
