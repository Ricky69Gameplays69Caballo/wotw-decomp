"""Differentially verify the whole original routine InquiryCallback (drive-info flag store) against the pristine DOL.

The routine makes no calls. The argument structure is placed in RAM at 0x81060000 with a randomized word at +0xC; the
DriveInfo halfword at 0x801ED600+2 and the flag halfword at 0x800030E6 are compared, together with the structure.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "InquiryCallback"
START = 0x8008874C
STRUCT = 0x81060000
STRUCT_SIZE = 0x20
DRIVE_INFO = 0x801ED600
FLAG = 0x800030E6
REPORT = ROOT / "build/research/whole-routine-inquirycallback-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0x8874C)
    cases = []
    for _ in range(96):
        word_c = rng.choice([0, 0, 1, 0xFFFFFFFF, rng.getrandbits(32)])
        drive = rng.getrandbits(16)
        seed = rng.getrandbits(32)
        cases.append((rng.getrandbits(32), word_c, drive, seed))

    def run(machine, start, first, word_c, drive, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        struct_bytes = bytearray(local.getrandbits(8) for _ in range(STRUCT_SIZE))
        struct_bytes[0xC:0x10] = word_c.to_bytes(4, "big")
        cpu.mem_write(STRUCT, bytes(struct_bytes))
        cpu.mem_write(DRIVE_INFO, bytes(local.getrandbits(8) for _ in range(8)))
        cpu.mem_write(DRIVE_INFO + 2, drive.to_bytes(2, "big"))
        cpu.mem_write(FLAG, bytes(local.getrandbits(8) for _ in range(2)))
        cpu.reg_write(UC_PPC_REG_3, first)
        cpu.reg_write(UC_PPC_REG_4, STRUCT)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (bytes(cpu.mem_read(STRUCT, STRUCT_SIZE)), bytes(cpu.mem_read(DRIVE_INFO, 8)),
                bytes(cpu.mem_read(FLAG, 2)))

    for index, (first, word_c, drive, seed) in enumerate(cases):
        expected = run(original, START, first, word_c, drive, seed)
        actual = run(candidate, candidate.symbols[NAME], first, word_c, drive, seed)
        if actual != expected:
            raise AssertionError({"case": index, "word_c": hex(word_c), "drive": hex(drive),
                "expected": expected[2].hex(), "actual": actual[2].hex()})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of InquiryCallback (no calls): the structure at argument2 (0x20 bytes with randomized +0xC word, zero and nonzero), the DriveInfo halfword at 0x801ED602 and the flag halfword at 0x800030E6 are compared for randomized cases.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_inquirycallback.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL InquiryCallback whole-routine comparisons")


if __name__ == "__main__":
    main()
