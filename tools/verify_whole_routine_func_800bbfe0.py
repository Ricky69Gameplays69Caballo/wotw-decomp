"""Differentially verify the whole original recursive routine func_800BBFE0 against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BBFE0"
START = 0x800BBFE0
PARTITION_CALL, PARTITION = 0x800BC000, 0x800BCD94
GLOBAL = 0x801F92A4
REPORT = ROOT / "build/research/whole-routine-func-800bbfe0-verification.json"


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


def setup(machine, low, high, global_before):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(GLOBAL, struct.pack(">i", global_before))
    cpu.reg_write(UC_PPC_REG_3, low & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_4, high & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def signed(value):
    value &= 0xFFFFFFFF
    return value - 0x100000000 if value & 0x80000000 else value


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, PARTITION_CALL) != PARTITION:
        raise AssertionError("partition call target mismatch")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "seed": 0}

    def hook(cpu, address, size, data):
        if address != PARTITION:
            return
        low = signed(cpu.reg_read(UC_PPC_REG_0 + 3))
        high = signed(cpu.reg_read(UC_PPC_REG_0 + 4))
        state["events"].append(("partition", low, high))
        # Deterministic pivot inside [low, high] derived from the arguments and the case seed.
        span = high - low + 1
        pivot = low + ((low * 31 + high * 7 + state["seed"]) % span)
        cpu.reg_write(UC_PPC_REG_0 + 3, pivot & 0xFFFFFFFF)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xBBFE0)
    ranges = [(0, 0), (1, 0), (0, 1), (0, 3), (2, 9), (5, 5), (-3, 4), (0, 12), (7, 7), (4, 18)]
    cases = []
    for low, high in ranges:
        for seed in range(6):
            cases.append((low, high, seed, rng.randrange(-100, 100)))
    for _ in range(200):
        low = rng.randrange(-20, 20)
        high = low + rng.randrange(-3, 16)
        cases.append((low, high, rng.getrandbits(16), rng.randrange(-100, 100)))

    for low, high, seed, global_before in cases:
        state["seed"] = seed
        state["events"] = []
        setup(original, low, high, global_before)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=2000000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": [low, high, seed], "reason": "original did not return"})
        expected = (list(state["events"]), bytes(original.cpu.mem_read(GLOBAL, 4)))

        state["events"] = []
        setup(candidate, low, high, global_before)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=2000000)
        actual = (list(state["events"]), bytes(candidate.cpu.mem_read(GLOBAL, 4)))
        if actual != expected:
            raise AssertionError({"case": [low, high, seed], "expected": expected[0][:6],
                                  "actual": actual[0][:6], "global": [expected[1].hex(), actual[1].hex()]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BBFE0: the recursive range routine runs in the DOL and in the candidate. The partition func_800BCD94 is intercepted at its call boundary with its (low, high) arguments recorded; the verifier returns a deterministic pivot inside the range so the recursion terminates. The event sequence (all partition calls, in order) and the final word at 0x801F92A4 are compared.",
        "dependencies": [{"name": "func_800BCD94", "address": hex(PARTITION),
            "treatment": "decoded from the DOL bl at 0x800BC000; intercepted at the call boundary; arguments compared; deterministic pivot inside the range"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bbfe0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BBFE0 whole-routine comparisons")


if __name__ == "__main__":
    main()
