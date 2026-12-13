"""Differentially verify the whole original routine func_800ABFD0 (block clear and two MMIO zero writes) against the
pristine DOL.

The SDK memset runs from the DOL in both executions. The hardware page at 0xCC000000 is mapped as ordinary memory and
the two MMIO words are compared as memory effects only; their hardware behavior is not modeled.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800ABFD0"
START = 0x800ABFD0
MEMSET_CALL, MEMSET = 0x800ABFEC, 0x80082874
BLOCK, BLOCK_SIZE = 0x801F01C0, 0x18
HW_BASE, HW_SIZE = 0xCC000000, 0x10000
WORDS = (0xCC006828, 0xCC00643C)
REPORT = ROOT / "build/research/whole-routine-func-800abfd0-verification.json"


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
    if branch_target(dol, MEMSET_CALL) != MEMSET:
        raise AssertionError({"call target": hex(branch_target(dol, MEMSET_CALL))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    for machine in (original, candidate):
        machine.cpu.mem_map(HW_BASE, HW_SIZE)

    rng = random.Random(0xABFD0)
    cases = [rng.getrandbits(32) for _ in range(64)]

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(BLOCK, bytes(local.getrandbits(8) for _ in range(BLOCK_SIZE + 8)))
        for word in WORDS:
            cpu.mem_write(word, struct.pack(">I", local.getrandbits(32)))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (bytes(cpu.mem_read(BLOCK, BLOCK_SIZE + 8)),
                tuple(bytes(cpu.mem_read(word, 4)) for word in WORDS))

    for seed in cases:
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"seed": seed, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800ABFD0: the SDK memset (0x80082874, from the DOL) clears 0x18 bytes at 0x801F01C0; the MMIO words at 0xCC006828 and 0xCC00643C are cleared. The hardware page 0xCC000000 is mapped as ordinary memory; MMIO hardware behavior is not modeled. The 24-byte block (plus 8 bytes after it) and both MMIO words are compared in full.",
        "dependencies": [
            {"name": "memset", "address": hex(MEMSET), "treatment": "decoded from the DOL bl at 0x800ABFEC; executed from the DOL"},
            {"name": "hardware page 0xCC000000", "address": hex(HW_BASE), "treatment": "mapped as ordinary memory in both executions; MMIO effects not modeled"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800abfd0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800ABFD0 whole-routine comparisons")


if __name__ == "__main__":
    main()
