"""Differentially verify the whole original routine func_8009E9D8 (CARD block chain walk) against the pristine DOL.

func_8009EA74 (0x8009EA74, decoded bl site 0x8009EA60) is intercepted: r3..r5 are recorded and a random value returned (the routine returns it
unchanged). Channels 0..3, a random table of halfwords at 0x80400000 (about one entry in four terminates the chain with 0xFFFF; the
block halfword +0x10 bounds the index), random start values. Return value, recorded call, table bytes and block bytes are compared.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8009E9D8"
START = 0x8009E9D8
CALLEE, SITE = 0x8009EA74, 0x8009EA60
BLOCKS = 0x801EF950
TABLE = 0x80400000
REPORT = ROOT / "build/research/whole-routine-func-8009e9d8-verification.json"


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
    state = {"events": [], "value": 0}

    def hook(cpu, address, size, data):
        if address == CALLEE:
            state["events"].append(tuple(cpu.reg_read(r) for r in (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5)))
            cpu.reg_write(UC_PPC_REG_3, state["value"])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x9E9D8)
    cases = [(i % 4, rng.getrandbits(32)) for i in range(256)]

    def run(machine, start, channel, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(BLOCKS, bytes(local.getrandbits(8) for _ in range(0x440)))
        block = BLOCKS + channel * 0x110
        if local.random() < 0.15:
            cpu.mem_write(block, bytes(4))
        else:
            cpu.mem_write(block, struct.pack(">I", local.getrandbits(32) | 1))
        limit = local.choice([5, 6, 12, 40])
        cpu.mem_write(block + 0x10, struct.pack(">H", limit + local.choice([0, 0, 1, 20])))
        cpu.mem_write(block + 0x88, struct.pack(">I", TABLE))
        entries = [0xFFFF if local.random() < 0.25 else local.randrange(0, limit + 8) for _ in range(64)]
        cpu.mem_write(TABLE, b"".join(struct.pack(">H", e) for e in entries))
        state["events"] = []
        state["value"] = local.getrandbits(32)
        cpu.reg_write(UC_PPC_REG_3, channel)
        cpu.reg_write(UC_PPC_REG_4, local.choice([0xFFFF, 0xFFFF, local.randrange(0, limit + 8), local.getrandbits(32)]))
        cpu.reg_write(UC_PPC_REG_5, local.getrandbits(32))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return cpu.reg_read(UC_PPC_REG_3), list(state["events"]), bytes(cpu.mem_read(TABLE, 128)), bytes(cpu.mem_read(BLOCKS, 0x440))

    for index_case, (channel, seed) in enumerate(cases):
        expected = run(original, START, channel, seed)
        actual = run(candidate, candidate.symbols[NAME], channel, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "channel": channel, "expected": expected[:2], "actual": actual[:2]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8009E9D8: 256 cases over channels 0..3 with random block words, random halfword chain tables (terminator, out-of-range and zero entries included) and random start values. func_8009EA74 is intercepted at its decoded bl site (r3..r5 recorded, random return). Return value, call, table bytes and block bytes are compared.",
        "dependencies": [{"name": "func_8009EA74", "address": hex(CALLEE), "treatment": "verified; intercepted at decoded bl site 0x8009EA60"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8009e9d8.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8009E9D8 whole-routine comparisons")


if __name__ == "__main__":
    main()
