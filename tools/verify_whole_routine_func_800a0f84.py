"""Differentially verify the whole original routine func_800A0F84 (record match against a stored pointer) against the pristine DOL.

func_800C91D4 (a byte-compare helper that returns the first byte difference, or zero) is intercepted at its call
boundary. The interception computes the same result in Python from the memory it is given, and the arguments are
recorded in order. The routine's two call sites are decoded from the DOL and asserted.
"""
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

NAME = "func_800A0F84"
START = 0x800A0F84
COMPARE = 0x800C91D4
CALLS = {0x800A0FD0: COMPARE, 0x800A0FE8: COMPARE}
SENTINEL = 0x801EFB70
CONTEXT, RECORD, STORED = 0x81130200, 0x81130100, 0x81130300
REPORT = ROOT / "build/research/whole-routine-func-800a0f84-verification.json"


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


def compare(cpu, left, right, count):
    for i in range(count):
        a = cpu.mem_read(left + i, 1)[0]
        b = cpu.mem_read(right + i, 1)[0]
        if a != b:
            return (a - b) & 0xFFFFFFFF
    return 0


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
        if address != COMPARE:
            return
        left, right, count = cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4), cpu.reg_read(UC_PPC_REG_0 + 5)
        state["events"].append(("compare", left, right, count))
        cpu.reg_write(UC_PPC_REG_3, compare(cpu, left, right, count))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xA0F84)
    cases = []
    for _ in range(96):
        first = rng.choice([0x00, 0xFF, rng.getrandbits(8)])
        context_mode = rng.choice(["sentinel", "stored", "stored", "random"])
        record_bytes = bytes(rng.getrandbits(8) for _ in range(8))
        stored_bytes = bytearray(record_bytes)
        if rng.random() < 0.5:
            stored_bytes[rng.randrange(6)] ^= 1 << rng.randrange(8)
        cases.append((first, context_mode, record_bytes, bytes(stored_bytes), rng.getrandbits(32)))

    def run(machine, start, first, context_mode, record_bytes, stored_bytes, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        record = bytearray(record_bytes)
        record[0] = first
        cpu.mem_write(RECORD, bytes(record))
        cpu.mem_write(STORED, bytes(stored_bytes))
        cpu.mem_write(STORED + 8, bytes(local.getrandbits(8) for _ in range(8)))
        if context_mode == "sentinel":
            stored = SENTINEL
        elif context_mode == "stored":
            stored = STORED
        else:
            stored = STORED + local.randrange(0, 4) * 2
        cpu.mem_write(CONTEXT + 0x10C, stored.to_bytes(4, "big"))
        cpu.mem_write(CONTEXT, bytes(local.getrandbits(8) for _ in range(0x100)))
        cpu.mem_write(CONTEXT + 0x10C, stored.to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_3, CONTEXT)
        cpu.reg_write(UC_PPC_REG_4, RECORD)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]),
            bytes(cpu.mem_read(CONTEXT + 0x10C, 4)), bytes(cpu.mem_read(RECORD, 8)))

    for index_case, (first, context_mode, record_bytes, stored_bytes, seed) in enumerate(cases):
        expected = run(original, START, first, context_mode, record_bytes, stored_bytes, seed)
        actual = run(candidate, candidate.symbols[NAME], first, context_mode, record_bytes, stored_bytes, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "first": first, "mode": context_mode,
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800A0F84: 96 cases covering the 0xFF sentinel, the 0x801EFB70 sentinel, matches and single-bit mismatches against a stored record, and random stored pointers. func_800C91D4 is intercepted with ordered arguments compared and a Python byte-compare result. The return value, recorded calls, the stored word and the record are compared.",
        "dependencies": [
            {"name": "func_800C91D4", "address": hex(COMPARE), "treatment": "decoded from DOL bl at 0x800A0FD0 and 0x800A0FE8; intercepted; arguments compared; result computed in Python from the same memory"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800a0f84.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800A0F84 whole-routine comparisons")


if __name__ == "__main__":
    main()
