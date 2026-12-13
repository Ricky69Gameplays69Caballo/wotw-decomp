"""Differentially verify the whole original routine func_800B55A4 (record builder) against the pristine DOL.

func_800B51BC (0x800B51BC) is intercepted at its decoded bl site (0x800B5630); the 19-word record at r3 is read and recorded. The word at
0x80188728 is zero in about a quarter of the cases and the three float words at 0x800F7E00/04/08 are randomized per case.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800B55A4"
START = 0x800B55A4
CALLEE, SITE = 0x800B51BC, 0x800B5630
POINTER = 0x80188728
FLOATS = [0x800F7E00, 0x800F7E04, 0x800F7E08]
REPORT = ROOT / "build/research/whole-routine-func-800b55a4-verification.json"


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
    if branch_target(dol, SITE) != CALLEE:
        raise AssertionError({"call target": hex(branch_target(dol, SITE))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == CALLEE:
            record = bytes(cpu.mem_read(cpu.reg_read(UC_PPC_REG_3), 19 * 4))
            state["events"].append(record)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xB55A4)
    cases = [rng.getrandbits(32) for _ in range(128)]

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(POINTER, struct.pack(">I", 0 if local.random() < 0.25 else local.getrandbits(32) | 1))
        for address in FLOATS:
            cpu.mem_write(address, struct.pack(">I", local.getrandbits(32)))
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return list(state["events"])

    for index_case, seed in enumerate(cases):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B55A4: 128 cases with a random (or zero) pointer word and three random float words (bit patterns, including NaNs). func_800B51BC is intercepted at its decoded bl site and the full 19-word stack record is compared; every record word is written by the routine.",
        "dependencies": [{"name": "func_800B51BC", "address": hex(CALLEE), "treatment": "intercepted at decoded bl site 0x800B5630; record compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b55a4.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B55A4 whole-routine comparisons")


if __name__ == "__main__":
    main()
