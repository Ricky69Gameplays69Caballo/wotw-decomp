"""Differentially verify the whole original routine func_800ADEB0 (buffer grow-and-move on an object) against the pristine DOL.

Six callees are intercepted at their bl sites, each decoded from the DOL and asserted: func_800AD234 (0x800ADED4), func_800C6F38 (0x800ADF18),
func_800AD198 (0x800ADF28), func_800C9264 (0x800ADF54, emulated in Python as an overlapping copy of the same memory), func_800C6FC8 (0x800ADF88),
func_800ACF24 (0x800ADF90). The allocators return a scripted block address in a fixture region. The object at 0x81110000 holds start, end and
limit words; start, end and the requested size are random, with the all-zero object in about a tenth of cases. The requested size is 0xFFFFFFFF in
a few cases so the first call happens. The object, the fixture buffers and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800ADEB0"
START = 0x800ADEB0
CALLS = {0x800ADED4: 0x800AD234, 0x800ADF18: 0x800C6F38, 0x800ADF28: 0x800AD198, 0x800ADF54: 0x800C9264,
    0x800ADF88: 0x800C6FC8, 0x800ADF90: 0x800ACF24}
AD234, C6F38, AD198, C9264, C6FC8, ACF24 = 0x800AD234, 0x800C6F38, 0x800AD198, 0x800C9264, 0x800C6FC8, 0x800ACF24
OBJECT = 0x81110000
DATA = 0x81120000
BLOCKS = 0x81140000
REPORT = ROOT / "build/research/whole-routine-func-800adeb0-verification.json"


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
    for site, target in CALLS.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "block": BLOCKS}

    def hook(cpu, address, size, data):
        r3, r4, r5 = cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4), cpu.reg_read(UC_PPC_REG_5)
        if address == AD234:
            state["events"].append(("ad234", r3, r4))
        elif address in (C6F38, AD198):
            state["events"].append(("alloc", address, r3))
            cpu.reg_write(UC_PPC_REG_3, state["block"])
        elif address == C9264:
            state["events"].append(("move", r3, r4, r5))
            data_bytes = bytes(cpu.mem_read(r4, r5)) if r5 else b""
            if r5:
                cpu.mem_write(r3, data_bytes)
            cpu.reg_write(UC_PPC_REG_3, r3)
        elif address in (C6FC8, ACF24):
            state["events"].append(("release", address, r3, r4))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.mem_map(0, 0x1000)
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xADEB0)
    cases = []
    for _ in range(96):
        if rng.random() < 0.1:
            start = end = limit = 0
        else:
            start = DATA + rng.randrange(0, 0x40)
            end = start + rng.randrange(0, 0x60)
            limit = end + rng.randrange(0, 0x100)
        size_request = 0xFFFFFFFF if rng.random() < 0.05 else rng.randrange(0, 0x120)
        block = BLOCKS + rng.randrange(0, 8) * 0x40
        cases.append((start, end, limit, size_request, block, rng.getrandbits(32)))

    def run(machine, start_address, start, end, limit, size_request, block, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["block"] = block
        cpu.mem_write(DATA, bytes(local.getrandbits(8) for _ in range(0x200)))
        cpu.mem_write(BLOCKS, bytes(local.getrandbits(8) for _ in range(0x400)))
        obj = bytearray(0x20)
        obj[0:4] = start.to_bytes(4, "big")
        obj[4:8] = end.to_bytes(4, "big")
        obj[0xC:0x10] = limit.to_bytes(4, "big")
        cpu.mem_write(OBJECT, bytes(obj))
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_4, size_request)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start_address, STOP, count=200000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(OBJECT, 0x20)), bytes(cpu.mem_read(DATA, 0x200)),
            bytes(cpu.mem_read(BLOCKS, 0x400)))

    for index_case, (start, end, limit, size_request, block, seed) in enumerate(cases):
        args = (start, end, limit, size_request, block, seed)
        expected = run(original, START, *args)
        actual = run(candidate, candidate.symbols[NAME], *args)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800ADEB0: 96 cases with random start, end and limit words (all zero in about a tenth), requests of 0 to 0x11F and 0xFFFFFFFF in a few cases. Six callees are intercepted at their decoded bl sites (func_800AD234, func_800C6F38, func_800AD198, func_800C9264 emulated as an overlapping copy, func_800C6FC8, func_800ACF24); the allocators return a fixture block. The object, the data and block fixtures and the recorded calls are compared in full.",
        "dependencies": [
            {"name": "func_800AD234", "address": hex(AD234), "treatment": "decoded from DOL bl at 0x800ADED4; intercepted; two arguments recorded"},
            {"name": "func_800C6F38", "address": hex(C6F38), "treatment": "decoded from DOL bl at 0x800ADF18; intercepted; scripted block"},
            {"name": "func_800AD198", "address": hex(AD198), "treatment": "decoded from DOL bl at 0x800ADF28; intercepted; scripted block"},
            {"name": "func_800C9264", "address": hex(C9264), "treatment": "decoded from DOL bl at 0x800ADF54; emulated as an overlapping copy"},
            {"name": "func_800C6FC8", "address": hex(C6FC8), "treatment": "decoded from DOL bl at 0x800ADF88; intercepted; two arguments recorded"},
            {"name": "func_800ACF24", "address": hex(ACF24), "treatment": "decoded from DOL bl at 0x800ADF90; intercepted; two arguments recorded"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800adeb0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800ADEB0 whole-routine comparisons")


if __name__ == "__main__":
    main()
