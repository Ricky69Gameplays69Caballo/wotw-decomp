"""Differentially verify the whole original routine func_800C9264 (memmove) against the pristine DOL.

The routine makes no calls. Each case places random bytes in a 0x200-byte buffer, picks a source and destination inside it with random
offsets (so overlaps occur in both directions and at all alignments), and a count of 0 to 0x90 (long enough for the original's word path).
The return value and the whole buffer are compared after each run.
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

NAME = "func_800C9264"
START = 0x800C9264
BUFFER, BUFFER_SIZE = 0x81130100, 0x200
REPORT = ROOT / "build/research/whole-routine-func-800c9264-verification.json"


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

    rng = random.Random(0x800C9264)
    cases = []
    for _ in range(96):
        count = rng.randrange(0, 0x91)
        destination = rng.randrange(0x40, 0xA0)
        source = rng.randrange(0x40, 0xA0)
        cases.append((destination, source, count, rng.getrandbits(32)))

    def run(machine, start, destination, source, count, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(BUFFER, bytes(local.getrandbits(8) for _ in range(BUFFER_SIZE)))
        cpu.reg_write(UC_PPC_REG_3, BUFFER + destination)
        cpu.reg_write(UC_PPC_REG_4, BUFFER + source)
        cpu.reg_write(UC_PPC_REG_5, count)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, bytes(cpu.mem_read(BUFFER, BUFFER_SIZE)))

    overlaps = {"backward": 0, "forward": 0}
    for index_case, (destination, source, count, seed) in enumerate(cases):
        expected = run(original, START, destination, source, count, seed)
        actual = run(candidate, candidate.symbols[NAME], destination, source, count, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "dst": destination, "src": source, "count": count,
                "expected": expected[0], "actual": actual[0]})
        if source < destination < source + count:
            overlaps["backward"] += 1
        else:
            overlaps["forward"] += 1

    source_file = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C9264 (memmove): 96 cases with random source and destination offsets inside a 0x200-byte buffer (overlaps in both directions and all alignments) and counts 0 to 0x90. The routine makes no calls. The return value and the whole buffer are compared in full. Overlap cases: " + json.dumps(overlaps) + ".",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source_file),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c9264.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C9264 whole-routine comparisons; overlaps {overlaps}")


if __name__ == "__main__":
    main()
