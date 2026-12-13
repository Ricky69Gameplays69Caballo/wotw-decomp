"""Differentially verify the whole original routine func_80080064 (24-byte record build and two calls) against the pristine
DOL.

func_8007FD24 and func_8007FE60 are intercepted at their call boundaries. For func_8007FE60 the 24 bytes at its pointer
argument are recorded at call time, since the record lives on the stack (its address differs between executions, its
contents must not). The flag word at 0x801ED394 is randomized (zero and nonzero).
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_80080064"
START = 0x80080064
CALLS = {0x800800D0: 0x8007FD24, 0x800800DC: 0x8007FE60}
FD24, FE60 = 0x8007FD24, 0x8007FE60
FLAG = 0x801ED394
REPORT = ROOT / "build/research/whole-routine-func-80080064-verification.json"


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
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == FD24:
            state["events"].append(("fd24", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == FE60:
            pointer = cpu.reg_read(UC_PPC_REG_3)
            record = bytes(cpu.mem_read(pointer, 0x18))
            state["events"].append(("fe60", record, cpu.reg_read(UC_PPC_REG_4)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x80064)
    cases = []
    for _ in range(96):
        args = [rng.getrandbits(32) for _ in range(4)]
        flag = rng.choice([0, 0, 1, rng.getrandbits(32)])
        cases.append((args, flag))

    def run(machine, start, args, flag):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(FLAG, struct.pack(">I", flag))
        cpu.reg_write(UC_PPC_REG_3, args[0])
        cpu.reg_write(UC_PPC_REG_4, args[1])
        cpu.reg_write(UC_PPC_REG_5, args[2])
        cpu.reg_write(UC_PPC_REG_6, args[3])
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return list(state["events"])

    for index, (args, flag) in enumerate(cases):
        expected = run(original, START, args, flag)
        actual = run(candidate, candidate.symbols[NAME], args, flag)
        if actual != expected:
            raise AssertionError({"case": index, "args": [hex(a) for a in args], "flag": hex(flag),
                "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_80080064: 96 cases with random arguments and flag zero/nonzero. func_8007FD24 is intercepted with arguments (0x18, argument2) compared; func_8007FE60 is intercepted and the 24 bytes of its record argument are compared by contents at call time (the record is a stack temporary, so its address is not compared). The ordered events are compared.",
        "dependencies": [
            {"name": "func_8007FD24", "address": hex(FD24), "treatment": "decoded from the DOL bl at 0x800800D0; intercepted; arguments compared"},
            {"name": "func_8007FE60", "address": hex(FE60), "treatment": "decoded from the DOL bl at 0x800800DC; intercepted; record contents and size compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_80080064.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_80080064 whole-routine comparisons")


if __name__ == "__main__":
    main()
