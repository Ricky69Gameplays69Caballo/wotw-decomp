"""Differentially verify the whole original routine func_8007F67C (device handshake with polled status) against the
pristine DOL.

The device functions (0x8007FAB4, 0x8007FAE0, 0x8007FACC) and func_8007FB5C are intercepted as void calls (the B5C
argument is recorded). func_8007FB1C returns scripted status values from a finite list; once the list is exhausted it
returns 0x12, which ends every polling loop, so both executions terminate with the same script. func_8007FB90 returns a
scripted word. The ordered events, the returned word and the script consumption are compared.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8007F67C"
START = 0x8007F67C
CALLS = {0x8007F688: 0x8007FAB4, 0x8007F68C: 0x8007FB1C, 0x8007F698: 0x8007FAE0, 0x8007F69C: 0x8007FB1C,
         0x8007F6B0: 0x8007FB5C, 0x8007F6D8: 0x8007FB90, 0x8007F6EC: 0x8007FACC}
AB4, AE0, B1C, B5C, B90, ACC = 0x8007FAB4, 0x8007FAE0, 0x8007FB1C, 0x8007FB5C, 0x8007FB90, 0x8007FACC
REPORT = ROOT / "build/research/whole-routine-func-8007f67c-verification.json"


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
    state = {"events": [], "status": [], "result": 0}

    def hook(cpu, address, size, data):
        if address in (AB4, AE0, ACC):
            state["events"].append((hex(address),))
        elif address == B5C:
            state["events"].append(("b5c", cpu.reg_read(UC_PPC_REG_3)))
        elif address == B1C:
            value = state["status"].pop(0) if state["status"] else 0x12
            state["events"].append(("status", value))
            cpu.reg_write(UC_PPC_REG_0 + 3, value)
        elif address == B90:
            state["events"].append(("b90",))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["result"])
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8F67C)
    cases = []
    for _ in range(96):
        status = [rng.choice([0, 0xFF, 0x12, 1, 0, 0xFF]) for _ in range(rng.randrange(0, 8))]
        result = rng.getrandbits(32)
        cases.append((status, result))

    def run(machine, start, status, result):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["status"] = list(status)
        state["result"] = result
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=200000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]))

    for index, (status, result) in enumerate(cases):
        expected = run(original, START, status, result)
        actual = run(candidate, candidate.symbols[NAME], status, result)
        if actual != expected:
            raise AssertionError({"case": index, "status": status, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8007F67C: 96 cases with scripted status sequences (zero, 0xFF, other values; the script ends with a value that stops every poll) and random results of func_8007FB90. The device calls (0x8007FAB4, 0x8007FAE0, 0x8007FACC), func_8007FB5C (argument 1) and the status poll func_8007FB1C are intercepted with ordered events compared. The short delay loop runs from the DOL.",
        "dependencies": [
            {"name": "func_8007FAB4", "address": hex(AB4), "treatment": "decoded from the DOL bl at 0x8007F688; intercepted; ordered call compared"},
            {"name": "func_8007FB1C", "address": hex(B1C), "treatment": "decoded from the DOL bl at 0x8007F68C and others; intercepted; scripted status"},
            {"name": "func_8007FAE0", "address": hex(AE0), "treatment": "decoded from the DOL bl at 0x8007F698 and others; intercepted; ordered call compared"},
            {"name": "func_8007FB5C", "address": hex(B5C), "treatment": "decoded from the DOL bl at 0x8007F6B0; intercepted; argument compared"},
            {"name": "func_8007FB90", "address": hex(B90), "treatment": "decoded from the DOL bl at 0x8007F6D8; intercepted; scripted result"},
            {"name": "func_8007FACC", "address": hex(ACC), "treatment": "decoded from the DOL bl at 0x8007F6EC; intercepted; ordered call compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8007f67c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8007F67C whole-routine comparisons")


if __name__ == "__main__":
    main()
