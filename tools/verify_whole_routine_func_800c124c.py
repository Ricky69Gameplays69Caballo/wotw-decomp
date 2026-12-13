"""Differentially verify the whole original routine func_800C124C (flag-gated setup sequence) against the pristine DOL.

func_800C03A8, func_800C1C6C, func_800C1840 and func_800C191C are intercepted at their call boundaries; each call is
recorded in order with its argument where it has one. The small-data flags (0x80259730..0x80259768) and the object
word at +0xC are randomized and compared in full after each run.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C124C"
START = 0x800C124C
R13 = 0x802613A0   # lwz/stw off(r13) with displacements -0x7C70 .. -0x7C40 reach 0x80259730..0x80259760
A_CALLS = {0x800C1278: "a", 0x800C1294: "a"}
C1C6C, C1840, C191C = 0x800C1C6C, 0x800C1840, 0x800C191C
CALLS = {0x800C12A4: C1C6C, 0x800C12AC: C1840, 0x800C12B0: C191C}
REGION_START, REGION_SIZE = 0x80259720, 0x50
OBJECT, OBJECT_SIZE = 0x81070000, 0x20
REPORT = ROOT / "build/research/whole-routine-func-800c124c-verification.json"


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
    a_target = branch_target(dol, 0x800C1278)
    for site in A_CALLS:
        if branch_target(dol, site) != a_target:
            raise AssertionError({"helper targets differ": hex(site)})
    for site, target in CALLS.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}
    hooked = {a_target: "a", C1C6C: "c1c6c", C1840: "c1840", C191C: "c191c"}

    def hook(cpu, address, size, data):
        if address not in hooked:
            return
        name = hooked[address]
        if name == "a":
            state["events"].append(("a", cpu.reg_read(UC_PPC_REG_3)))
        else:
            state["events"].append((name,))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x124C)
    cases = []
    for _ in range(96):
        f730 = rng.choice([0, 0, 1, rng.getrandbits(32)])
        f758 = rng.choice([0, 1, rng.getrandbits(32)])
        seed = rng.getrandbits(32)
        cases.append((f730, f758, seed))

    def run(machine, start, f730, f758, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        region = bytearray(local.getrandbits(8) for _ in range(REGION_SIZE))
        struct.pack_into(">I", region, 0x730 - 0x720, f730)
        struct.pack_into(">I", region, 0x758 - 0x720, f758)
        cpu.mem_write(REGION_START, bytes(region))
        cpu.mem_write(OBJECT, bytes(local.getrandbits(8) for _ in range(OBJECT_SIZE)))
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(REGION_START, REGION_SIZE)),
                bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)))

    for index, (f730, f758, seed) in enumerate(cases):
        expected = run(original, START, f730, f758, seed)
        actual = run(candidate, candidate.symbols[NAME], f730, f758, seed)
        if actual != expected:
            raise AssertionError({"case": index, "f730": hex(f730), "f758": hex(f758),
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C124C: the flag at 0x80259730 (gate), the flag at 0x80259758 (branch) with random values, and the call sequence func_800C03A8 (0x800F9200, then 0x800F921C on one branch), func_800C1C6C, func_800C1840 and func_800C191C. The small-data region (0x80259720..0x80259770) and the object word are compared in full. The callees are intercepted; their internal effects are not modeled.",
        "dependencies": [
            {"name": "func_800C03A8", "address": hex(a_target), "treatment": "decoded from the DOL bl at 0x800C1278 (and 0x800C1294); intercepted; argument compared"},
            {"name": "func_800C1C6C", "address": hex(C1C6C), "treatment": "decoded from the DOL bl at 0x800C12A4; intercepted"},
            {"name": "func_800C1840", "address": hex(C1840), "treatment": "decoded from the DOL bl at 0x800C12AC; intercepted"},
            {"name": "func_800C191C", "address": hex(C191C), "treatment": "decoded from the DOL bl at 0x800C12B0; intercepted"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c124c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C124C whole-routine comparisons")


if __name__ == "__main__":
    main()
