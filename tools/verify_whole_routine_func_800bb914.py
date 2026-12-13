"""Differentially verify the whole original routine func_800BB914 (entry-flag scan with retry) against the pristine DOL.

func_800BAF00 is intercepted at its call boundary. Each intercepted call records its index argument and writes a
scripted flag value into that entry (the script is finite and ends in 1, so the retry loop always terminates; the
same script is used for both executions). The events and the global block and entry table are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BB914"
START = 0x800BB914
RELEASE_CALL = 0x800BB95C
RELEASE = 0x800BAF00
GLOBAL = 0x801F7D64
GLOBAL_SIZE = 0x24
TABLE = 0x81030000
ENTRY_SIZE = 32
MAX_ENTRIES = 8
REPORT_PATH = ROOT / "build/research/whole-routine-func-800bb914-verification.json"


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
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, RELEASE_CALL) != RELEASE:
        raise AssertionError({"call target": hex(branch_target(dol, RELEASE_CALL))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "script": []}

    def hook(cpu, address, size, data):
        if address != RELEASE:
            return
        index = cpu.reg_read(UC_PPC_REG_3) & 0xFFFF
        value = state["script"].pop(0) if state["script"] else 1
        base = struct.unpack(">I", bytes(cpu.mem_read(GLOBAL + 0x1C, 4)))[0]
        cpu.mem_write(base + index * ENTRY_SIZE + 0x1F, bytes([value]))
        state["events"].append(("release", index, value))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xBB914)
    cases = []
    for count in range(0, MAX_ENTRIES + 1):
        for _ in range(12):
            cases.append((count, rng.getrandbits(32)))
    cases += [(rng.randrange(0, MAX_ENTRIES + 1), rng.getrandbits(32)) for _ in range(128)]

    def run(machine, start, count, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        table = bytearray(local.getrandbits(8) for _ in range(MAX_ENTRIES * ENTRY_SIZE))
        for entry in range(MAX_ENTRIES):
            table[entry * ENTRY_SIZE + 0x1F] = local.choice([0, 0, 1, 2, 0xFF])
        script = [local.choice([0, 1]) for _ in range(local.randrange(0, 4))]
        block = bytearray(local.getrandbits(8) for _ in range(GLOBAL_SIZE))
        struct.pack_into(">I", block, 0x1C, TABLE)
        struct.pack_into(">I", block, 0x20, count)
        cpu.mem_write(GLOBAL, bytes(block))
        cpu.mem_write(TABLE, bytes(table))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        state["script"] = list(script)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(GLOBAL, GLOBAL_SIZE)),
                bytes(cpu.mem_read(TABLE, MAX_ENTRIES * ENTRY_SIZE)))

    for index, (count, seed) in enumerate(cases):
        expected = run(original, START, count, seed)
        actual = run(candidate, candidate.symbols[NAME], count, seed)
        if actual != expected:
            raise AssertionError({"case": index, "count": count, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BB914: the entry scan over counts 0 to 8 with random table flags and scripted flag outcomes of func_800BAF00. func_800BAF00 is intercepted at its call boundary; its index argument and the flag write it performs (scripted, finite, ending in 1) are recorded. The global block (0x801F7D64..0x801F7D88) and the 8-entry table are compared in full.",
        "dependencies": [
            {"name": "func_800BAF00", "address": hex(RELEASE), "treatment": "decoded from the DOL bl at 0x800BB95C; intercepted; scripted flag write; index argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bb914.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BB914 whole-routine comparisons")


if __name__ == "__main__":
    main()
