"""Differentially verify the whole original routine func_800C29DC against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C29DC"
START = 0x800C29DC
STRCPY_CALL, STRCPY = 0x800C2A08, 0x80082AD4
BUFFER = 0x80204B60
SDA_SITES = {0x800C2A10: 0x8025976C, 0x800C2A14: 0x8025978C, 0x800C2A18: 0x80259D84, 0x800C2A1C: 0x80259770}
SOURCE = 0x81360000
REPORT = ROOT / "build/research/whole-routine-func-800c29dc-verification.json"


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


def sda_offset(dol, address):
    word = struct.unpack(">I", dol.read(address, 4))[0]
    value = word & 0xFFFF
    return value - 0x10000 if value & 0x8000 else value


def setup(machine, text, a, b, c, r13_value, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(SOURCE, text + b"\x00")
    cpu.mem_write(BUFFER, bytes(rng.getrandbits(8) for _ in range(0x80)))
    for address in SDA_SITES.values():
        cpu.mem_write(address, struct.pack(">I", rng.getrandbits(32)))
    cpu.reg_write(UC_PPC_REG_13, r13_value)
    cpu.reg_write(UC_PPC_REG_3, SOURCE)
    cpu.reg_write(UC_PPC_REG_4, a)
    cpu.reg_write(UC_PPC_REG_5, b)
    cpu.reg_write(UC_PPC_REG_6, c)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, STRCPY_CALL) != STRCPY:
        raise AssertionError("strcpy target mismatch")
    # Each small-data store uses r13 + offset; all must agree on a single r13 base.
    bases = {sda_offset(dol, site): None for site in SDA_SITES}
    implied = {site: SDA_SITES[site] - sda_offset(dol, site) for site in SDA_SITES}
    if len(set(implied.values())) != 1:
        raise AssertionError({"small-data bases disagree": {hex(k): hex(v) for k, v in implied.items()}})
    r13_value = next(iter(implied.values()))
    del bases

    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0x29DC)
    cases = []
    for length in (0, 1, 7, 31, 62):
        for _ in range(3):
            text = bytes(rng.randrange(1, 256) for _ in range(length))
            cases.append((text, rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    def watched(machine):
        cpu = machine.cpu
        return (bytes(cpu.mem_read(BUFFER, 0x80)),
                tuple(struct.unpack(">I", bytes(cpu.mem_read(a, 4)))[0] for a in SDA_SITES.values()))

    for text, a, b, c, seed in cases:
        setup(original, text, a, b, c, r13_value, seed)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=200000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"text": text.hex(), "reason": "original did not return"})
        expected = watched(original)

        setup(candidate, text, a, b, c, r13_value, seed)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=200000)
        actual = watched(candidate)
        if actual != expected:
            raise AssertionError({"text": text.hex(), "buffer_equal": actual[0] == expected[0],
                                  "sda": [[hex(x) for x in expected[1]], [hex(x) for x in actual[1]]]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C29DC: the SDK strcpy (0x80082AD4, executed from the DOL) copies the source string (length 0..62) into the 0x80204B60 buffer; the second, third and fourth arguments and the constant 1 are stored to the small-data words 0x8025976C, 0x8025978C, 0x80259D84 and 0x80259770 (aligned through a single r13 base, which the verifier checks). The 0x80-byte buffer and the four words are compared.",
        "dependencies": [{"name": "strcpy", "address": hex(STRCPY),
            "treatment": "decoded from the DOL bl at 0x800C2A08; executed from the pristine DOL in both executions"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c29dc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C29DC whole-routine comparisons")


if __name__ == "__main__":
    main()
