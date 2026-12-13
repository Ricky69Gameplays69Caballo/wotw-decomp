"""Differentially verify the whole original routine func_800C9350 (strchr-style scan) against the pristine DOL.

The routine makes no calls. Each case places a random string at one of eight offsets (all four alignments, with and without a
word boundary nearby), with the terminating zero and the target byte at random positions, then compares the returned address
and the 64-byte buffer after the run. The argument's high 24 bits are random, so the low-byte masking is exercised.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C9350"
START = 0x800C9350
BUFFER, BUFFER_SIZE = 0x81130100, 64
REPORT = ROOT / "build/research/whole-routine-func-800c9350-verification.json"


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

    rng = random.Random(0x9350)
    cases = []
    for _ in range(96):
        offset = rng.randrange(0, 8)
        character = rng.choice([0, rng.randrange(1, 256), rng.randrange(1, 256)])
        length = rng.randrange(0, 40)
        body = bytearray()
        for _ in range(length):
            value = rng.randrange(1, 256)
            if value == character and rng.random() < 0.8:
                value = rng.randrange(1, 256)
            body.append(value)
        if character != 0 and rng.random() < 0.5 and body:
            body[rng.randrange(len(body))] = character
        body.append(0)
        while len(body) < BUFFER_SIZE - offset:
            body.append(rng.getrandbits(8))
        argument2 = (rng.getrandbits(24) << 8) | character
        cases.append((offset, bytes(body), argument2, rng.getrandbits(32)))

    def run(machine, start, offset, body, argument2, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        buffer = bytearray(local.getrandbits(8) for _ in range(BUFFER_SIZE))
        buffer[offset:offset + len(body)] = body[:BUFFER_SIZE - offset]
        cpu.mem_write(BUFFER, bytes(buffer))
        cpu.reg_write(UC_PPC_REG_3, BUFFER + offset)
        cpu.reg_write(UC_PPC_REG_4, argument2)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, bytes(cpu.mem_read(BUFFER, BUFFER_SIZE)))

    for index_case, (offset, body, argument2, seed) in enumerate(cases):
        expected = run(original, START, offset, body, argument2, seed)
        actual = run(candidate, candidate.symbols[NAME], offset, body, argument2, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "offset": offset, "argument2": hex(argument2),
                "expected": hex(expected[0]), "actual": hex(actual[0])})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C9350: 96 cases with strings at all four alignments and a word boundary nearby, a random terminator and target byte, zero targets, and random high bits in the second argument. The routine makes no calls. The return value and the 64-byte buffer are compared in full.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c9350.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C9350 whole-routine comparisons")


if __name__ == "__main__":
    main()
