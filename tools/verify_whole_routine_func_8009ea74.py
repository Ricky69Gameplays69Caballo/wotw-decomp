"""Differentially verify the whole original routine func_8009EA74 (CARD block write start) against the pristine DOL.

func_8009ED84 (0x8009ED84, site 0x8009EAC8), func_80089D50 (0x80089D50, site 0x8009EAD4) and func_8009E1E0 (0x8009E1E0, site 0x8009EAFC) are
intercepted at decoded bl sites; r3..r6 (r3..r4 for the second, r3..r5 for the third) are recorded in order. Channels 0..3 with a random
0x2000-aligned or unaligned buffer and random block words. The recorded calls, the buffer's first 16 bytes and the block bytes are compared.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8009EA74"
START = 0x8009EA74
SITES = {0x8009EAC8: 0x8009ED84, 0x8009EAD4: 0x80089D50, 0x8009EAFC: 0x8009E1E0}
ARGS = {0x8009ED84: 4, 0x80089D50: 2, 0x8009E1E0: 3}
REGS = [UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6]
BLOCKS = 0x801EF950
BUFFER = 0x80400000
REPORT = ROOT / "build/research/whole-routine-func-8009ea74-verification.json"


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
    for site, target in SITES.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address in ARGS:
            state["events"].append((address, *[cpu.reg_read(r) for r in REGS[:ARGS[address]]]))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x9EA74)
    cases = [(i % 4, rng.getrandbits(32)) for i in range(128)]

    def run(machine, start, channel, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(BLOCKS, bytes(local.getrandbits(8) for _ in range(0x440)))
        buffer = BUFFER + local.choice([0, 0x2000, 0x4000, 0x6000, 0x10])
        cpu.mem_write(buffer, bytes(local.getrandbits(8) for _ in range(16)))
        cpu.mem_write(BLOCKS + channel * 0x110 + 0x80, struct.pack(">I", BUFFER + local.choice([0, 0x2000, local.getrandbits(8) << 5])))
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_3, channel)
        cpu.reg_write(UC_PPC_REG_4, buffer)
        cpu.reg_write(UC_PPC_REG_5, local.getrandbits(32))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return list(state["events"]), bytes(cpu.mem_read(buffer, 16)), bytes(cpu.mem_read(BLOCKS, 0x440))

    for index_case, (channel, seed) in enumerate(cases):
        expected = run(original, START, channel, seed)
        actual = run(candidate, candidate.symbols[NAME], channel, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "channel": channel, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8009EA74: 128 cases over channels 0..3 with random block words and buffer placement. Three callees are intercepted at decoded bl sites with their argument registers recorded in order. Calls, the buffer's first 16 bytes and the block bytes are compared.",
        "dependencies": [{"name": hex(a), "address": hex(a), "treatment": "intercepted at decoded bl site"} for a in ARGS],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8009ea74.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8009EA74 whole-routine comparisons")


if __name__ == "__main__":
    main()
