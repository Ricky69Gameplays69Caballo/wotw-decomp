"""Differentially verify the whole original routine func_8009F67C (three-helper status code) against the pristine DOL.

func_8009EF34, func_8009F1B8 and func_8009F3F8 are intercepted at their call boundaries. Each returns a scripted
integer; the ordered calls and their arguments are recorded. The return value and events are compared.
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

NAME = "func_8009F67C"
START = 0x8009F67C
CALLS = {0x8009F694: 0x8009EF34, 0x8009F6AC: 0x8009F1B8, 0x8009F6BC: 0x8009F3F8}
EF34, F1B8, F3F8 = 0x8009EF34, 0x8009F1B8, 0x8009F3F8
REPORT = ROOT / "build/research/whole-routine-func-8009f67c-verification.json"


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
    state = {"events": [], "script": []}

    def hook(cpu, address, size, data):
        if address not in (EF34, F1B8, F3F8):
            return
        value = state["script"].pop(0)
        if address == EF34:
            state["events"].append(("ef34", cpu.reg_read(UC_PPC_REG_3)))
        elif address == F1B8:
            state["events"].append(("f1b8", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        else:
            state["events"].append(("f3f8", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        cpu.reg_write(UC_PPC_REG_0 + 3, value & 0xFFFFFFFF)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x9F67C)
    cases = []
    for _ in range(96):
        argument = rng.choice([0, 1, 0xFFFFFFFF, rng.getrandbits(32)])
        first = rng.choice([-1, 0, 3, -2147483648, rng.randrange(-8, 8)])
        second = rng.choice([-1, 0, 1, 2, rng.randrange(-4, 4)])
        third = rng.choice([-1, 0, 1, 2, rng.randrange(-4, 4)])
        cases.append((argument, [first, second, third]))

    def run(machine, start, argument, script):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["script"] = [v & 0xFFFFFFFF for v in script]
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_3, argument)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]))

    for index, (argument, script) in enumerate(cases):
        # The helper script has three entries; the first call stops the routine when it is negative.
        expected = run(original, START, argument, script)
        actual = run(candidate, candidate.symbols[NAME], argument, script)
        if actual != expected:
            raise AssertionError({"case": index, "argument": hex(argument), "script": script,
                "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8009F67C: 96 cases with random arguments and scripted results of the three helpers (negative, zero, and small positive values, including the minimum integer). The return value and the ordered helper calls with their arguments are compared.",
        "dependencies": [
            {"name": "func_8009EF34", "address": hex(EF34), "treatment": "decoded from the DOL bl at 0x8009F694; intercepted; scripted result"},
            {"name": "func_8009F1B8", "address": hex(F1B8), "treatment": "decoded from the DOL bl at 0x8009F6AC; intercepted; scripted result; arguments compared"},
            {"name": "func_8009F3F8", "address": hex(F3F8), "treatment": "decoded from the DOL bl at 0x8009F6BC; intercepted; scripted result; arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8009f67c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8009F67C whole-routine comparisons")


if __name__ == "__main__":
    main()
