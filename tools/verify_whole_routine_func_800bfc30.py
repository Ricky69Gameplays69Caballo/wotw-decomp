"""Differentially verify the whole original routine func_800BFC30 against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BFC30"
START, MEMSET_CALL, MEMSET = 0x800BFC30, 0x800BFC64, 0x80082874
BLOCK = 0x802583F8
REGION = (BLOCK + 0x32C, 0x200)
WORDS = (0x10, 0x0C, 0x1C)
GUARDS = (-4, 0x08, 0x14, 0x18, 0x520, 0x530)
REPORT = ROOT / "build/research/whole-routine-func-800bfc30-verification.json"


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


def setup(machine, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    for offset in WORDS + GUARDS:
        cpu.mem_write(BLOCK + offset, struct.pack(">I", rng.getrandbits(32)))
    cpu.mem_write(REGION[0] - 4, struct.pack(">I", rng.getrandbits(32)))
    cpu.mem_write(REGION[0], bytes(rng.getrandbits(8) for _ in range(REGION[1])))
    cpu.mem_write(REGION[0] + REGION[1], struct.pack(">I", rng.getrandbits(32)))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def read_state(machine):
    cpu = machine.cpu
    words = [bytes(cpu.mem_read(BLOCK + o, 4)) for o in WORDS]
    guards = [bytes(cpu.mem_read(BLOCK + o, 4)) for o in GUARDS]
    region = bytes(cpu.mem_read(REGION[0], REGION[1]))
    edges = [bytes(cpu.mem_read(REGION[0] - 4, 4)), bytes(cpu.mem_read(REGION[0] + REGION[1], 4))]
    return words, guards, region, edges, cpu.reg_read(UC_PPC_REG_1)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, MEMSET_CALL) != MEMSET:
        raise AssertionError("memset call target mismatch")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    cases = 256
    for seed in range(cases):
        setup(original, seed)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"seed": seed, "reason": "original did not return"})
        expected = read_state(original)

        setup(candidate, seed)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = read_state(candidate)
        if actual != expected:
            raise AssertionError({"seed": seed, "reason": "state mismatch",
                "words": [[w.hex() for w in expected[0]], [w.hex() for w in actual[0]]]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: cases},
        "dol_sha1": dol.sha1, "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BFC30: three words in the 0x802583F8 block, the 0x200-byte region at +0x32C cleared by the SDK memset (executed from the DOL at 0x80082874 in both executions, not intercepted), guard words and edge words around the region compared, and stack pointer and return through LR compared.",
        "dependencies": [{"name": "memset", "address": hex(MEMSET),
            "treatment": "decoded from the DOL bl at 0x800BFC64; executed from the pristine DOL in both executions"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bfc30.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {cases} pristine-DOL func_800BFC30 whole-routine comparisons")


if __name__ == "__main__":
    main()
