"""Differentially verify the whole original routine func_8002103C (indexed entry update) against the pristine DOL.

The routine reads the game globals pointer at 0x801A5B44 and its owner word at +0x4FC. func_8000650C (0x8000650C) is probed up to
three times and intercepted; its scripted results come from a per-case sequence. The routine calls an indirect callback through the
entry pointer at +0x24. The fixture points that callback at one of two intercepted stub addresses (0x81500000 or 0x81510000), so the
indirect call is recorded and returns through LR. func_800123A8, func_80012358, func_8001288C and func_80012988 are decoded from the
DOL and intercepted. The 0x8000 bytes of the object at 0x81550000, the entry table, the record and all recorded calls are compared.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8002103C"
START = 0x8002103C
PROBE = 0x8000650C
CALLEES = {0x800123A8: "func_800123A8", 0x80012358: "func_80012358", 0x8001288C: "func_8001288C",
    0x80012988: "func_80012988"}
STUBS = (0x81500000, 0x81510000)
CALL_SITES = ((0x8002106C, PROBE), (0x80021084, PROBE), (0x8002110C, PROBE), (0x800210D4, 0x800123A8),
    (0x800210FC, 0x80012358), (0x80021138, 0x8001288C), (0x80021160, 0x80012988))
R13 = 0x802613A0
GLOB_POINTER = 0x801A5B44
GLOB = 0x81540000
OBJECT = 0x81550000
OBJECT_SIZE = 0x8000
ENTRY_TABLE = 0x81560000
REPORT = ROOT / "build/research/whole-routine-func-8002103c-verification.json"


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
    state = {"calls": [], "script": []}
    intercepted = set(CALLEES) | {PROBE} | set(STUBS)
    ARGUMENT_COUNT = {PROBE: 3, 0x800123A8: 1, 0x80012358: 1, 0x8001288C: 4, 0x80012988: 4, STUBS[0]: 1, STUBS[1]: 1}

    def hook(cpu, address, size, data):
        if address not in intercepted:
            return
        count = ARGUMENT_COUNT[address]
        arguments = tuple(cpu.reg_read(reg) for reg in (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6)[:count])
        state["calls"].append((address, arguments))
        if address == PROBE:
            result = state["script"].pop(0) if state["script"] else 0
            cpu.reg_write(UC_PPC_REG_3, result & 0xFFFFFFFF)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8002103C)

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["calls"] = []
        state["script"] = [local.choice([0, 0, 1, 2, -1]) for _ in range(8)]
        obj = bytearray(local.getrandbits(8) for _ in range(OBJECT_SIZE))
        index = local.randrange(0, 4)
        for slot in range(4):
            obj[0x641C + 4 * slot:0x641C + 4 * slot + 4] = local.randrange(0, 4).to_bytes(4, "big")
        for slot in range(4):
            entry = ENTRY_TABLE + 0x40 * slot
            obj[0x42DC + 0x740 * slot:0x42DC + 0x740 * slot + 4] = entry.to_bytes(4, "big")
        cpu.mem_write(OBJECT, bytes(obj))
        entries = bytearray(local.getrandbits(8) for _ in range(0x100))
        for slot in range(4):
            base = 0x40 * slot
            entries[base + 0x20:base + 0x22] = local.randrange(-0x400, 0x400).to_bytes(2, "big", signed=True)
            entries[base + 0x24:base + 0x28] = local.choice(STUBS).to_bytes(4, "big")
        cpu.mem_write(ENTRY_TABLE, bytes(entries))
        glob = bytearray(local.getrandbits(8) for _ in range(0x500))
        glob[0x4FC:0x500] = local.getrandbits(32).to_bytes(4, "big")
        cpu.mem_write(GLOB, bytes(glob))
        cpu.mem_write(GLOB_POINTER, GLOB.to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_4, index)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["calls"]), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)), bytes(cpu.mem_read(ENTRY_TABLE, 0x100)),
            bytes(cpu.mem_read(GLOB, 0x500)))

    seeds = [rng.getrandbits(32) for _ in range(96)]
    for index_case, seed in enumerate(seeds):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed,
                "expected_calls": [(hex(a), [hex(v) for v in r]) for a, r in expected[0]],
                "actual_calls": [(hex(a), [hex(v) for v in r]) for a, r in actual[0]],
                "memory_equal": [expected[i] == actual[i] for i in (1, 2, 3)]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(seeds)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8002103C: 96 fixtures with an index of 0 to 3, slot words of 0 to 3, random entry halfwords, two possible callback stubs, and a scripted probe sequence for func_8000650C. The probe, func_800123A8, func_80012358, func_8001288C, func_80012988, and the indirect callbacks at 0x81500000 and 0x81510000 are intercepted in both machines, and their arguments are compared. The object, entry table, globals and recorded calls are compared in full.",
        "dependencies": [
            {"name": "func_8000650C", "address": hex(PROBE), "treatment": "decoded from DOL bl at 0x8002106C, 0x80021084 and 0x8002110C; intercepted; scripted result"},
            {"name": "func_800123A8", "address": "0x800123A8", "treatment": "decoded from DOL bl at 0x800210D4; intercepted; arguments recorded"},
            {"name": "func_80012358", "address": "0x80012358", "treatment": "decoded from DOL bl at 0x800210FC; intercepted; arguments recorded"},
            {"name": "func_8001288C", "address": "0x8001288C", "treatment": "decoded from DOL bl at 0x80021138; intercepted; arguments recorded"},
            {"name": "func_80012988", "address": "0x80012988", "treatment": "decoded from DOL bl at 0x80021160; intercepted; arguments recorded"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8002103c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(seeds)} pristine-DOL func_8002103C whole-routine comparisons")


if __name__ == "__main__":
    main()
