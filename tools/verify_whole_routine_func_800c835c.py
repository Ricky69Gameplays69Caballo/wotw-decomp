"""Differentially verify the whole original routine func_800C835C (stream buffer setup) against the pristine DOL.

func_800C951C (0x800C951C) is intercepted at its bl site (decoded and asserted): arguments are recorded, it writes a random record of 12 words
at r5 (so the record is defined in both runs) with the second word's type bits biased toward 0x8000, and returns a scripted value (negative
about one time in four). The stream structure is random, with the +0x28 word biased to 0x800C874C, flags and descriptor biased to cover
every path. The structure bytes, recorded calls and the stack record contents seen by the callee are compared.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C835C"
START = 0x800C835C
CALLEE, SITE = 0x800C951C, 0x800C83A8
FILE = 0x80400000
SIZE = 0x100
REPORT = ROOT / "build/research/whole-routine-func-800c835c-verification.json"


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
    if branch_target(dol, SITE) != CALLEE:
        raise AssertionError({"call target": hex(branch_target(dol, SITE))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "script": None}

    def hook(cpu, address, size, data):
        if address == CALLEE:
            script = state["script"]
            args = (cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4))
            words = [script.getrandbits(32) for _ in range(12)]
            words[1] = (words[1] & ~0xF000) | script.choice([0x8000, 0x8000, 0x4000, 0xA000, 0x0000])
            cpu.mem_write(cpu.reg_read(UC_PPC_REG_5), b"".join(struct.pack(">I", w) for w in words))
            state["events"].append((args, tuple(words)))
            cpu.reg_write(UC_PPC_REG_3, script.choice([0, 0, 0, 0xFFFFFFFF]))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xC835C)
    cases = [rng.getrandbits(32) for _ in range(256)]

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        data = bytearray(local.getrandbits(8) for _ in range(SIZE))
        flags = local.getrandbits(16) & ~2 if local.random() < 0.8 else local.getrandbits(16) | 2
        descriptor = local.choice([0, 1, 3, 0xFFFF, 0x8000, local.getrandbits(16)])
        data[0xC:0xE] = struct.pack(">H", flags)
        data[0xE:0x10] = struct.pack(">H", descriptor)
        data[0x28:0x2C] = struct.pack(">I", local.choice([0x800C874C, 0x800C874C, 0x800C8750, local.getrandbits(32)]))
        cpu.mem_write(FILE, bytes(data))
        state["events"] = []
        state["script"] = random.Random(seed ^ 0x3C3C)
        cpu.reg_write(UC_PPC_REG_3, FILE)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return list(state["events"]), bytes(cpu.mem_read(FILE, SIZE))

    for index_case, seed in enumerate(cases):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C835C: 256 cases with random stream structures biased to reach every path. func_800C951C is intercepted at its decoded bl site; it writes a defined 12-word stack record and returns scripted values. Structure bytes and recorded calls are compared.",
        "dependencies": [{"name": "func_800C951C", "address": hex(CALLEE), "treatment": "intercepted at decoded bl site 0x800C83A8; writes scripted record, scripted return"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c835c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C835C whole-routine comparisons")


if __name__ == "__main__":
    main()
