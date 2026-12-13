"""Differentially verify the whole original routine func_800BC040 (float table rebuild) against the pristine DOL.

The routine passes its r3 argument to func_800B6E08 (0x800B6E08, decoded from the bl at 0x800BC050), which is intercepted in both
machines: the argument is recorded and a scripted integer is returned in r3 (1 selects the constant at 0x800F8690, anything else
selects 0x800F8694). The float record at *0x801F9330 holds the values read at offsets 0x28 and 0x38. The fixture uses random float
bit patterns mixed with ordinary values, so the divisions produce finite, infinite and NaN results that are compared bit for bit.
The table region 0x801F9330 to 0x801F93A0, the record, and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BC040"
START = 0x800BC040
HELPER = 0x800B6E08
CALL_SITE = 0x800BC050
R13 = 0x802613A0
POINTER = 0x801F9330
RECORD = 0x81300000
TABLE_REGION = (0x801F9330, 0x70)
REPORT = ROOT / "build/research/whole-routine-func-800bc040-verification.json"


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
    if branch_target(dol, CALL_SITE) != HELPER:
        raise AssertionError({"call target": hex(branch_target(dol, CALL_SITE))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"calls": [], "return": 0}

    def hook(cpu, address, size, data):
        if address != HELPER:
            return
        state["calls"].append(cpu.reg_read(UC_PPC_REG_3))
        cpu.reg_write(UC_PPC_REG_3, state["return"])
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x800BC040)
    ordinary = [1.0, -1.0, 0.5, 2.0, -3.25, 0.0, -0.0, 100.0, 1e-3, -7.5]

    def float_bits(local):
        if local.random() < 0.5:
            return struct.unpack(">I", struct.pack(">f", local.choice(ordinary)))[0]
        return local.getrandbits(32)

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["calls"] = []
        state["return"] = local.choice([1, 1, 0, 2, 0xFFFFFFFF])
        record = bytearray(local.getrandbits(8) for _ in range(0x40))
        for offset in (0x28, 0x38):
            record[offset:offset + 4] = float_bits(local).to_bytes(4, "big")
        cpu.mem_write(RECORD, bytes(record))
        cpu.mem_write(TABLE_REGION[0], bytes(local.getrandbits(8) for _ in range(TABLE_REGION[1])))
        cpu.mem_write(POINTER, RECORD.to_bytes(4, "big"))
        argument = local.getrandbits(32)
        cpu.reg_write(UC_PPC_REG_3, argument)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["calls"]), bytes(cpu.mem_read(TABLE_REGION[0], TABLE_REGION[1])),
            bytes(cpu.mem_read(RECORD, 0x40)), bytes(cpu.mem_read(POINTER, 4)))

    seeds = [rng.getrandbits(32) for _ in range(96)]
    for index_case, seed in enumerate(seeds):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(seeds)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BC040: 96 fixtures with a random argument in r3, a random or ordinary float record at offsets 0x28 and 0x38, and a scripted func_800B6E08 result of 1, 0, 2, or -1. func_800B6E08 is decoded from the bl at 0x800BC050, intercepted in both machines, and its r3 argument is recorded. The table region 0x801F9330 to 0x801F93A0, the record and the pointer are compared in full.",
        "dependencies": [
            {"name": "func_800B6E08", "address": hex(HELPER), "treatment": "decoded from DOL bl at 0x800BC050; intercepted; r3 argument recorded; scripted integer returned; side effects not modelled"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bc040.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(seeds)} pristine-DOL func_800BC040 whole-routine comparisons")


if __name__ == "__main__":
    main()
