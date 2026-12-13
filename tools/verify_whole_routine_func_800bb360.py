"""Differentially verify the whole original routine func_800BB360 (gated record walk with copy and render-list call) against the pristine DOL.

PSR_ClipAndAddObjectToRenderList (0x800B8B68, decoded from the bl at 0x800BB43C) is intercepted; it records its argument in order. The gate
word at 0x80188978 is zero in about a quarter of cases. The control block at 0x801F7D64 holds the record base pointer at +0x10 (set to a
fixture array at 0x81130000) and the count at +0x28 (0 to 4). Each 0xE8-byte record has random words, with +0xE0 equal to 0x0000FFFF in about
a quarter of cases. The record array, the control block, and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BB360"
START = 0x800BB360
CALLEE = 0x800B8B68
CALL_SITE = 0x800BB43C
GATE = 0x80188978
BLOCK, BLOCK_SIZE = 0x801F7D64, 0x30
RECORDS, RECORD_SIZE, RECORD_COUNT = 0x81130000, 0xE8, 4
REPORT = ROOT / "build/research/whole-routine-func-800bb360-verification.json"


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
    if branch_target(dol, CALL_SITE) != CALLEE:
        raise AssertionError({"call target": hex(branch_target(dol, CALL_SITE))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == CALLEE:
            state["events"].append(("render", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xBB360)
    cases = []
    for _ in range(96):
        gate = 0 if rng.random() < 0.25 else rng.getrandbits(32) | 1
        count = rng.randrange(0, RECORD_COUNT + 1)
        skip = [rng.random() < 0.25 for _ in range(RECORD_COUNT)]
        cases.append((gate, count, skip, rng.getrandbits(32)))

    def run(machine, start, gate, count, skip, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        cpu.mem_write(GATE, gate.to_bytes(4, "big"))
        block = bytearray(local.getrandbits(8) for _ in range(BLOCK_SIZE))
        block[0x10:0x14] = RECORDS.to_bytes(4, "big")
        block[0x28:0x2C] = count.to_bytes(4, "big")
        cpu.mem_write(BLOCK, bytes(block))
        records = bytearray(local.getrandbits(8) for _ in range(RECORD_SIZE * RECORD_COUNT))
        for index, skipped in enumerate(skip):
            base = index * RECORD_SIZE
            records[base + 0xE0:base + 0xE4] = (0x0000FFFF if skipped else local.getrandbits(32) & 0xFFFF0000 | 0x0001).to_bytes(4, "big")
            records[base + 0xE4:base + 0xE8] = local.getrandbits(32).to_bytes(4, "big")
        cpu.mem_write(RECORDS, bytes(records))
        cpu.reg_write(UC_PPC_REG_3, 0)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(RECORDS, RECORD_SIZE * RECORD_COUNT)),
            bytes(cpu.mem_read(BLOCK, BLOCK_SIZE)))

    branches = {"gated_off": 0, "gated_on": 0}
    for index_case, (gate, count, skip, seed) in enumerate(cases):
        expected = run(original, START, gate, count, skip, seed)
        actual = run(candidate, candidate.symbols[NAME], gate, count, skip, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "gate": gate, "count": count, "expected": expected[0], "actual": actual[0]})
        branches["gated_off" if gate == 0 else "gated_on"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BB360: 96 cases with the gate zero (about a quarter) or nonzero, a count of 0 to 4, and records with +0xE0 equal to 0x0000FFFF in about a quarter of cases. PSR_ClipAndAddObjectToRenderList (0x800B8B68, decoded from the bl at 0x800BB43C) is intercepted with its argument recorded. The record array, the control block and the recorded calls are compared in full. Branch counts: " + json.dumps(branches) + ".",
        "dependencies": [
            {"name": "PSR_ClipAndAddObjectToRenderList", "address": hex(CALLEE), "treatment": "decoded from DOL bl at 0x800BB43C; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bb360.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BB360 whole-routine comparisons; branches {branches}")


if __name__ == "__main__":
    main()
