"""Differentially verify the whole original routine func_800BF8CC (indexed table dispatch) against the pristine DOL.

func_800C16DC returns a scripted value (a finite list, default 0); func_800C12CC and func_800C11A4 are intercepted and
their arguments recorded. The table block (0x802583F8, 0x540 bytes including the flag, index, entry and result words)
is randomized and compared in full after each run.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BF8CC"
START = 0x800BF8CC
CALLS = {0x800BF918: 0x800C16DC, 0x800BF948: 0x800C12CC, 0x800BF954: 0x800C11A4}
C16DC, C12CC, C11A4 = 0x800C16DC, 0x800C12CC, 0x800C11A4
BASE, BLOCK_SIZE = 0x802583F8, 0x540
REPORT = ROOT / "build/research/whole-routine-func-800bf8cc-verification.json"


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
    for site, target in CALLS.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "results": []}

    def hook(cpu, address, size, data):
        if address == C16DC:
            value = state["results"].pop(0) if state["results"] else 0
            state["events"].append(("c16dc", cpu.reg_read(UC_PPC_REG_3), value))
            cpu.reg_write(UC_PPC_REG_0 + 3, value)
        elif address == C12CC:
            state["events"].append(("c12cc", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                cpu.reg_read(UC_PPC_REG_5), cpu.reg_read(UC_PPC_REG_6)))
        elif address == C11A4:
            state["events"].append(("c11a4", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xBF8CC)
    cases = []
    for _ in range(128):
        index = rng.randrange(0, 128)
        argument = rng.getrandbits(32)
        flag = rng.choice([0, 0, 1, rng.getrandbits(32)])
        entry_nonzero = rng.random() < 0.8
        results = [rng.choice([0, 1, rng.getrandbits(32)]) for _ in range(rng.randrange(0, 3))]
        seed = rng.getrandbits(32)
        cases.append((index, argument, flag, entry_nonzero, results, seed))

    def run(machine, start, index, argument, flag, entry_nonzero, results, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        block = bytearray(local.getrandbits(8) for _ in range(BLOCK_SIZE))
        struct.pack_into(">I", block, 0x0, flag)
        arr_off = 0x32C + index * 4
        struct.pack_into(">I", block, arr_off, (local.getrandbits(32) | 1) if entry_nonzero else 0)
        cpu.mem_write(BASE, bytes(block))
        state["results"] = list(results)
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_3, index)
        cpu.reg_write(UC_PPC_REG_4, argument)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(BASE, BLOCK_SIZE)))

    for index_case, (index, argument, flag, entry_nonzero, results, seed) in enumerate(cases):
        expected = run(original, START, index, argument, flag, entry_nonzero, results, seed)
        actual = run(candidate, candidate.symbols[NAME], index, argument, flag, entry_nonzero, results, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "index": index, "flag": hex(flag),
                "entry_nonzero": entry_nonzero, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BF8CC: 128 cases over table indices 0 to 127 with zero and nonzero entries, zero and nonzero flags, and scripted results of func_800C16DC (zero, nonzero). func_800C16DC returns a scripted value; func_800C12CC and func_800C11A4 are intercepted with their arguments recorded. The 0x540-byte table block (flag, index, entry, result words) is compared in full.",
        "dependencies": [
            {"name": "func_800C16DC", "address": hex(C16DC), "treatment": "decoded from the DOL bl at 0x800BF918; intercepted; scripted return value"},
            {"name": "func_800C12CC", "address": hex(C12CC), "treatment": "decoded from the DOL bl at 0x800BF948; intercepted; four arguments compared"},
            {"name": "func_800C11A4", "address": hex(C11A4), "treatment": "decoded from the DOL bl at 0x800BF954; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bf8cc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BF8CC whole-routine comparisons")


if __name__ == "__main__":
    main()
