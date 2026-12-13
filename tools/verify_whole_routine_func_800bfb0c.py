"""Differentially verify the whole original routine func_800BFB0C (word-array compaction) against the pristine DOL.

The routine works on the state record at 0x802583F8. It optionally calls func_800BFACC (decoded from the bl at 0x800BFB48) and
always calls func_800C16A0 (decoded from the bl at 0x800BFC18) last. Both callees are intercepted in both machines: their arguments
are recorded and they return through LR without running. The fixture gives the record random words at +0x1C (count), +0x32C (word
array), +0x52C and +0x530, with keys chosen so that matches, shifts, zero holes and no-match cases all occur. The record's first 0x540
bytes and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BFB0C"
START = 0x800BFB0C
R13 = 0x802613A0
RECORD = 0x802583F8
REGION = (RECORD, 0x540)
CALLEE_ACCUMULATE = 0x800BFACC
CALLEE_FINISH = 0x800C16A0
CALL_SITES = ((0x800BFB48, CALLEE_ACCUMULATE), (0x800BFC18, CALLEE_FINISH))
REPORT = ROOT / "build/research/whole-routine-func-800bfb0c-verification.json"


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
    for site, target in CALL_SITES:
        if branch_target(dol, site) != target:
            raise AssertionError({"call site": hex(site), "target": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"calls": []}
    intercepted = {CALLEE_ACCUMULATE: 1, CALLEE_FINISH: 2}

    def hook(cpu, address, size, data):
        if address not in intercepted:
            return
        arguments = (cpu.reg_read(UC_PPC_REG_3),) if address == CALLEE_ACCUMULATE else (
            cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4))
        state["calls"].append((address, arguments))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x800BFB0C)

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["calls"] = []
        count = local.randrange(0, 24)
        keys = [local.randrange(1, 9) for _ in range(8)]
        record = bytearray(local.getrandbits(8) for _ in range(REGION[1]))
        record[0x1C:0x20] = count.to_bytes(4, "big")
        for slot in range(64):
            value = local.choice(keys) if local.random() < 0.6 else local.choice([0, local.randrange(1, 9), local.getrandbits(32)])
            record[0x32C + 4 * slot:0x32C + 4 * slot + 4] = value.to_bytes(4, "big")
        key = local.choice(keys + [0, 0x100])
        for offset in (0x52C, 0x530):
            record[offset:offset + 4] = (key if local.random() < 0.5 else local.getrandbits(32)).to_bytes(4, "big")
        cpu.mem_write(REGION[0], bytes(record))
        cpu.reg_write(UC_PPC_REG_3, key)
        cpu.reg_write(UC_PPC_REG_4, local.getrandbits(32))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["calls"]), bytes(cpu.mem_read(REGION[0], REGION[1])))

    seeds = [rng.getrandbits(32) for _ in range(96)]
    matched = 0
    for index_case, seed in enumerate(seeds):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed})
        matched += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(seeds)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BFB0C: 96 fixtures with a random word-array count of 0 to 23, 64 array words mixing keys, zeros and random values, and keys that match, miss, or equal zero. func_800BFACC (0x800BFACC, decoded from 0x800BFB48) and func_800C16A0 (0x800C16A0, decoded from 0x800BFC18) are intercepted in both machines and their arguments are compared. The 0x540-byte state record at 0x802583F8 is compared in full.",
        "dependencies": [
            {"name": "func_800BFACC", "address": hex(CALLEE_ACCUMULATE), "treatment": "decoded from DOL bl at 0x800BFB48; intercepted; argument recorded; side effects not modelled"},
            {"name": "func_800C16A0", "address": hex(CALLEE_FINISH), "treatment": "decoded from DOL bl at 0x800BFC18; intercepted; arguments recorded; side effects not modelled"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bfb0c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {matched} pristine-DOL func_800BFB0C whole-routine comparisons")


if __name__ == "__main__":
    main()
