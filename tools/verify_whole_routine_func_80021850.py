"""Differentially verify the whole original routine func_80021850 (table byte step with a sound) against the pristine DOL.

func_8000650C (verified probe; intercepted, its three arguments recorded, its return scripted per call from zero or one) and StartFeSound__6CAudioi
at 0x8007AAAC (decoded from the bl sites at 0x800218FC and 0x80021944; intercepted, its two arguments recorded) are the callees. The probe's bl
sites (0x80021880, 0x80021898, 0x800218B0) are decoded and asserted. The glob pointer at 0x801A5B44 names a block at 0x81150000 with the flag word
at +0x4FC, the table pointer at +0x518 (0x81160000, a byte table) and the sound object word at +0x2D894. The object at 0x81100000 has per-entry
weight words at +0x641C + 4*idx, each 0 to 3, so the table index stays small. The object, the glob block, the table and the recorded calls are
compared in full.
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

NAME = "func_80021850"
START = 0x80021850
PROBE, SOUND = 0x8000650C, 0x8007AAAC
PROBE_SITES = [0x80021880, 0x80021898, 0x800218B0]
SOUND_SITES = [0x800218FC, 0x80021944]
GLOB_POINTER = 0x801A5B44
GLOB, GLOB_SIZE = 0x81150000, 0x2D8A0
TABLE, TABLE_SIZE = 0x81160000, 0x100
OBJECT, OBJECT_SIZE = 0x81100000, 0x6440
REPORT = ROOT / "build/research/whole-routine-func-80021850-verification.json"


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
    for site in PROBE_SITES:
        if branch_target(dol, site) != PROBE:
            raise AssertionError({"probe site": hex(site), "decoded": hex(branch_target(dol, site))})
    for site in SOUND_SITES:
        if branch_target(dol, site) != SOUND:
            raise AssertionError({"sound site": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "probe_returns": []}

    def hook(cpu, address, size, data):
        if address == PROBE:
            state["events"].append(("probe", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4), cpu.reg_read(UC_PPC_REG_5)))
            value = state["probe_returns"].pop(0) if state["probe_returns"] else 0
            cpu.reg_write(UC_PPC_REG_3, value)
        elif address == SOUND:
            state["events"].append(("sound", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x80021850)
    cases = []
    for _ in range(96):
        index = rng.randrange(0, 4)
        weights = [rng.randrange(0, 4) for _ in range(4)]
        probes = [rng.choice([0, 1]) for _ in range(3)]
        table_values = [rng.choice([0, 1, 2, 4, 5, rng.getrandbits(8)]) for _ in range(0x100)]
        cases.append((index, weights, probes, table_values, rng.getrandbits(32)))

    def run(machine, start, index, weights, probes, table_values, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["probe_returns"] = list(probes)
        glob = bytearray(local.getrandbits(8) for _ in range(GLOB_SIZE))
        glob[0x518:0x51C] = TABLE.to_bytes(4, "big")
        glob[0x4FC:0x500] = local.getrandbits(32).to_bytes(4, "big")
        cpu.mem_write(GLOB, bytes(glob))
        cpu.mem_write(GLOB_POINTER, GLOB.to_bytes(4, "big"))
        cpu.mem_write(TABLE, bytes(table_values))
        obj = bytearray(local.getrandbits(8) for _ in range(OBJECT_SIZE))
        for entry in range(4):
            obj[0x641C + 4 * entry:0x641C + 4 * entry + 4] = weights[entry].to_bytes(4, "big")
        cpu.mem_write(OBJECT, bytes(obj))
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_4, index)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)), bytes(cpu.mem_read(TABLE, TABLE_SIZE)),
            bytes(cpu.mem_read(GLOB, GLOB_SIZE)))

    branches = {"sound": 0, "silent": 0}
    for index_case, (index, weights, probes, table_values, seed) in enumerate(cases):
        args = (index, weights, probes, table_values, seed)
        expected = run(original, START, *args)
        actual = run(candidate, candidate.symbols[NAME], *args)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected[0], "actual": actual[0]})
        branches["sound" if any(e[0] == "sound" for e in expected[0]) else "silent"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_80021850: 96 cases with entry indices 0 to 3, weight words 0 to 3, scripted probe returns (zero or one), and random table bytes. func_8000650C (probe) and StartFeSound__6CAudioi (0x8007AAAC) are intercepted; all bl sites are decoded and asserted. The object, the glob block, the table and the recorded calls are compared in full. Sound and silent cases: " + json.dumps(branches) + ".",
        "dependencies": [
            {"name": "func_8000650C", "address": hex(PROBE), "treatment": "verified; decoded from DOL bl at 0x80021880, 0x80021898 and 0x800218B0; intercepted; scripted return"},
            {"name": "StartFeSound__6CAudioi", "address": hex(SOUND), "treatment": "decoded from DOL bl at 0x800218FC and 0x80021944; intercepted; two arguments recorded"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_80021850.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_80021850 whole-routine comparisons; branches {branches}")


if __name__ == "__main__":
    main()
