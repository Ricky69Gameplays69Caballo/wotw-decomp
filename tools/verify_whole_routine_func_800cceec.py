"""Differentially verify the whole original routine func_800CCEEC (scaled float store under interrupts) against the pristine DOL.

OSDisableInterrupts, OSRestoreInterrupts and __cvt_fp2unsigned are intercepted at their call boundaries. The two
conversion results are scripted per case, so both sides of the clamp are exercised. The float argument is passed in f1
as the double bit pattern of a single-precision value. The context block and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13,
    UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800CCEEC"
START = 0x800CCEEC
R13 = 0x802613A0
DISABLE, RESTORE, CVT = 0x8008B060, 0x8008B088, 0x8007FF04
CALLS = {0x800CCF10: DISABLE, 0x800CCF60: RESTORE, 0x800CCF24: CVT, 0x800CCF30: CVT}
CONTEXT, CONTEXT_SIZE = 0x81130200, 0x200
REPORT = ROOT / "build/research/whole-routine-func-800cceec-verification.json"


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
    state = {"events": [], "interrupts": 0, "conversions": []}

    def hook(cpu, address, size, data):
        if address == DISABLE:
            state["events"].append(("disable",))
            cpu.reg_write(UC_PPC_REG_3, state["interrupts"])
        elif address == RESTORE:
            state["events"].append(("restore", cpu.reg_read(UC_PPC_REG_3)))
        elif address == CVT:
            state["events"].append(("cvt", cpu.reg_read(UC_PPC_REG_FPR1)))
            cpu.reg_write(UC_PPC_REG_3, state["conversions"].pop(0))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xCCEEC)

    def conversion_value():
        return rng.choice([rng.getrandbits(32), 0x40000, 0x3FFFF, 0x40001, rng.randrange(0, 0x80000)])

    cases = []
    for _ in range(96):
        argument = struct.unpack(">f", struct.pack(">f", rng.uniform(-3.0, 12.0)))[0]
        cases.append((argument, [conversion_value(), conversion_value()], rng.getrandbits(32), rng.getrandbits(32)))

    def run(machine, start, argument, conversions, interrupts, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["interrupts"] = interrupts
        state["conversions"] = list(conversions)
        cpu.mem_write(CONTEXT, bytes(local.getrandbits(8) for _ in range(CONTEXT_SIZE)))
        bits = struct.unpack(">Q", struct.pack(">d", argument))[0]
        cpu.reg_write(UC_PPC_REG_FPR1, bits)
        cpu.reg_write(UC_PPC_REG_3, CONTEXT)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(CONTEXT, CONTEXT_SIZE)))

    for index_case, (argument, conversions, interrupts, seed) in enumerate(cases):
        expected = run(original, START, argument, conversions, interrupts, seed)
        actual = run(candidate, candidate.symbols[NAME], argument, conversions, interrupts, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "argument": argument, "conversions": conversions,
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800CCEEC: 96 cases with random single-precision arguments from -3 to 12, scripted conversion pairs covering both sides of the 0x40000 clamp, and random interrupt states. The 0x200-byte context block and the ordered recorded calls are compared in full.",
        "dependencies": [
            {"name": "OSDisableInterrupts", "address": hex(DISABLE), "treatment": "decoded from DOL bl at 0x800CCF10; intercepted; returns scripted state"},
            {"name": "OSRestoreInterrupts", "address": hex(RESTORE), "treatment": "decoded from DOL bl at 0x800CCF60; intercepted; argument compared"},
            {"name": "__cvt_fp2unsigned", "address": hex(CVT), "treatment": "decoded from DOL bl at 0x800CCF24 and 0x800CCF30; intercepted; argument compared; result scripted"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800cceec.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800CCEEC whole-routine comparisons")


if __name__ == "__main__":
    main()
