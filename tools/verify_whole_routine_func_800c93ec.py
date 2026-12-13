"""Differentially verify the whole original routine func_800C93EC (strncmp) against the pristine DOL.

The routine makes no calls. Each case places two random strings in a 64-byte buffer at random alignments (0 to 3 bytes each). The strings
share a random prefix and then either terminate together, differ at a random position, or run past the count. The count is 0 to 40 and
sometimes runs past the terminator. The return value and both buffers are compared in full. The original's word-at-a-time path is
exercised by aligned, equal, zero-free prefixes, and the byte path by everything else.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C93EC"
START = 0x800C93EC
BUFFER, BUFFER_SIZE = 0x81130100, 0x80
LEFT, RIGHT = 0x81130100, 0x81130140
REPORT = ROOT / "build/research/whole-routine-func-800c93ec-verification.json"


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

    rng = random.Random(0x800C93EC)
    cases = []
    for _ in range(96):
        left_offset = rng.randrange(0, 4)
        right_offset = rng.randrange(0, 4)
        prefix = bytes(rng.choice([rng.randrange(1, 256), 0x41, 0x42]) for _ in range(rng.randrange(0, 20)))
        if rng.random() < 0.4:
            # Terminate both strings together, so the zero-byte path is taken.
            left_tail, right_tail = b"\x00", b"\x00"
        elif rng.random() < 0.5:
            left_tail = bytes([rng.randrange(1, 256)])
            right_tail = bytes([rng.randrange(1, 256)]) + b"\x00"
        else:
            left_tail = bytes(rng.randrange(1, 256) for _ in range(rng.randrange(0, 6))) + b"\x00"
            right_tail = prefix and bytes(rng.randrange(1, 256) for _ in range(rng.randrange(0, 6))) + b"\x00"
        count = rng.randrange(0, 41)
        cases.append((left_offset, right_offset, prefix, left_tail, right_tail, count, rng.getrandbits(32)))

    def run(machine, start, left_offset, right_offset, prefix, left_tail, right_tail, count, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        buffer = bytearray(local.getrandbits(8) for _ in range(BUFFER_SIZE))
        left_bytes = prefix + left_tail
        right_bytes = prefix + right_tail
        buffer[left_offset:left_offset + len(left_bytes)] = left_bytes[:BUFFER_SIZE - left_offset]
        right_start = 0x40 + right_offset
        buffer[right_start:right_start + len(right_bytes)] = right_bytes[:BUFFER_SIZE - right_start]
        cpu.mem_write(BUFFER, bytes(buffer))
        cpu.reg_write(UC_PPC_REG_3, BUFFER + left_offset)
        cpu.reg_write(UC_PPC_REG_4, BUFFER + right_start)
        cpu.reg_write(UC_PPC_REG_5, count)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, bytes(cpu.mem_read(BUFFER, BUFFER_SIZE)))

    results = {"zero": 0, "nonzero": 0}
    for index_case, (left_offset, right_offset, prefix, left_tail, right_tail, count, seed) in enumerate(cases):
        args = (left_offset, right_offset, prefix, left_tail, right_tail, count, seed)
        expected = run(original, START, *args)
        actual = run(candidate, candidate.symbols[NAME], *args)
        if actual != expected:
            raise AssertionError({"case": index_case, "count": count, "expected": expected[0], "actual": actual[0]})
        results["zero" if expected[0] == 0 else "nonzero"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C93EC (strncmp): 96 cases with strings at random alignments (0 to 3) sharing a random prefix, terminating together or differing, and counts 0 to 40 (some past the terminator). The routine makes no calls. The return value and the 64-byte buffer are compared in full. Return counts: " + json.dumps(results) + ".",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c93ec.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C93EC whole-routine comparisons; returns {results}")


if __name__ == "__main__":
    main()
