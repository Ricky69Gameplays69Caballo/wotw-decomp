"""Differentially verify the whole original routine func_800A1018 (buffer classifier) against the pristine DOL.

The routine reads the record pointer at argument1+0x10C and the buffer at argument2. Its compares go through func_800C91D4 (0x800C91D4),
decoded at six call sites in the routine. That callee is intercepted in both machines: its arguments are recorded, and it returns
a scripted int from a per-case sequence (0 means equal, anything else means different). The byte at 0x80259632 is randomized per case,
as are the buffer flags at +0x34. The fixture covers the 0xFF first byte, the built-in key, the record pointer, and both flag paths.
The object, the buffer, the record, the built-in key bytes, the flag byte, and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800A1018"
START = 0x800A1018
COMPARE = 0x800C91D4
CALL_SITES = (0x800A1060, 0x800A1078, 0x800A10C4, 0x800A10DC, 0x800A1108, 0x800A1120)
R13 = 0x802613A0
OBJECT, BUFFER, RECORD, BUILTIN, FLAG = 0x81400000, 0x81420000, 0x81430000, 0x801EFB70, 0x80259632
REGIONS = [(OBJECT, 0x120), (BUFFER, 0x40), (RECORD, 0x10), (BUILTIN, 0x10), (FLAG, 1)]
REPORT = ROOT / "build/research/whole-routine-func-800a1018-verification.json"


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
    for site in CALL_SITES:
        if branch_target(dol, site) != COMPARE:
            raise AssertionError({"call site": hex(site), "target": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"calls": [], "script": []}

    def hook(cpu, address, size, data):
        if address != COMPARE:
            return
        state["calls"].append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4), cpu.reg_read(UC_PPC_REG_5)))
        result = state["script"].pop(0) if state["script"] else 1
        cpu.reg_write(UC_PPC_REG_3, result & 0xFFFFFFFF)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x800A1018)

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["calls"] = []
        state["script"] = [local.choice([0, 0, 1, -1]) for _ in range(12)]
        buffer = bytearray(local.getrandbits(8) for _ in range(0x40))
        if local.random() < 0.15:
            buffer[0] = 0xFF
        elif buffer[0] == 0xFF:
            buffer[0] = 0xFE
        buffer[0x34] = local.getrandbits(8) if local.random() < 0.5 else local.choice([0x20, 0x40, 0x60, 0x00])
        record_bytes = bytearray(local.getrandbits(8) for _ in range(0x10))
        if local.random() < 0.5:
            record_bytes[0:6] = buffer[0:6]
        builtin_bytes = bytearray(local.getrandbits(8) for _ in range(0x10))
        if local.random() < 0.5:
            builtin_bytes[0:6] = buffer[0:6]
        flag = local.choice([0x00, 0x20, 0x40, 0x60, 0xFF, local.getrandbits(8)])
        pointer_choice = local.random()
        obj = bytearray(local.getrandbits(8) for _ in range(0x120))
        pointer = BUILTIN if pointer_choice < 0.2 else RECORD
        obj[0x10C:0x110] = pointer.to_bytes(4, "big")
        cpu.mem_write(OBJECT, bytes(obj))
        cpu.mem_write(BUFFER, bytes(buffer))
        cpu.mem_write(RECORD, bytes(record_bytes))
        cpu.mem_write(BUILTIN, bytes(builtin_bytes))
        cpu.mem_write(FLAG, bytes([flag]))
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_4, BUFFER)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        memory = [bytes(cpu.mem_read(address, length)) for address, length in REGIONS]
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["calls"]), memory)

    seeds = [rng.getrandbits(32) for _ in range(96)]
    results = {}
    for index_case, seed in enumerate(seeds):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed, "expected": expected[0], "actual": actual[0]})
        key = str(struct.unpack(">i", struct.pack(">I", expected[0]))[0])
        results[key] = results.get(key, 0) + 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(seeds)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800A1018: 96 fixtures covering the 0xFF first byte, the built-in key pointer, the record pointer, matching and mismatching bytes, and all four flag combinations in byte 0x34 masked with the byte at 0x80259632. func_800C91D4 (0x800C91D4) is decoded at six call sites (0x800A1060 to 0x800A1120), intercepted in both machines, and given a scripted int per call. Its arguments are compared. Return values: " + json.dumps(results) + ".",
        "dependencies": [
            {"name": "func_800C91D4", "address": hex(COMPARE), "treatment": "decoded from DOL bl at six call sites; intercepted; arguments recorded; scripted 0 or nonzero result; side effects not modelled"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800a1018.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(seeds)} pristine-DOL func_800A1018 whole-routine comparisons; returns {results}")


if __name__ == "__main__":
    main()
