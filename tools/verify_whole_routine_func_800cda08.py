"""Differentially verify the whole original routine func_800CDA08 against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800CDA08"
START = 0x800CDA08
DISABLE_CALL, WORKER_CALL, RESTORE_CALL = 0x800CDA20, 0x800CDA2C, 0x800CDA34
DISABLE, WORKER, RESTORE = 0x8008B060, 0x800CD878, 0x8008B088
REPORT = ROOT / "build/research/whole-routine-func-800cda08-verification.json"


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


def setup(machine, arg):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_3, arg)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    targets = [branch_target(dol, a) for a in (DISABLE_CALL, WORKER_CALL, RESTORE_CALL)]
    if targets != [DISABLE, WORKER, RESTORE]:
        raise AssertionError({"call targets": [hex(t) for t in targets]})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"previous": 0, "events": []}

    def hook_calls(cpu, address, size, data):
        if address == DISABLE:
            cpu.reg_write(UC_PPC_REG_0 + 3, state["previous"] & 0xFFFFFFFF)
            state["events"].append(("disable",))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        elif address == WORKER:
            state["events"].append(("worker", cpu.reg_read(UC_PPC_REG_0 + 3)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        elif address == RESTORE:
            state["events"].append(("restore", cpu.reg_read(UC_PPC_REG_0 + 3)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_calls)

    rng = random.Random(0xCDA08)
    args = [0, 1, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF, rng.getrandbits(32)]
    previous_values = [0, 1, 0x8000, 0xFFFFFFFF, rng.getrandbits(32)]
    cases = [(a, p) for a in args for p in previous_values]
    cases += [(rng.getrandbits(32), rng.getrandbits(32)) for _ in range(512)]

    for arg, previous in cases:
        state["previous"] = previous
        state["events"] = []
        setup(original, arg)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": [arg, previous], "reason": "original did not return"})
        expected = (original.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]))

        state["events"] = []
        setup(candidate, arg)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = (candidate.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]))
        if actual != expected:
            raise AssertionError({"case": [arg, previous], "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)},
        "dol_sha1": dol.sha1, "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800CDA08: OSDisableInterrupts (0x8008B060), func_800CD878 (0x800CD878) and OSRestoreInterrupts (0x8008B088) are intercepted at their call boundaries; the worker receives the argument, the restore receives the value returned by the disable call, and the routine returns 1 in r3. Event sequences and the return value are compared.",
        "dependencies": [
            {"name": "OSDisableInterrupts", "address": hex(DISABLE), "treatment": "decoded from the DOL bl at 0x800CDA20; intercepted; deterministic return value"},
            {"name": "func_800CD878", "address": hex(WORKER), "treatment": "decoded from the DOL bl at 0x800CDA2C; intercepted; argument compared"},
            {"name": "OSRestoreInterrupts", "address": hex(RESTORE), "treatment": "decoded from the DOL bl at 0x800CDA34; intercepted; argument compared to the disable return"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800cda08.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800CDA08 whole-routine comparisons")


if __name__ == "__main__":
    main()
