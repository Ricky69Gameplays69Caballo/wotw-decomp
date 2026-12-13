"""Differentially verify the whole original routine func_800916A8 (handle table search with interrupt guard) against the pristine DOL.

OSDisableInterrupts (0x8008B060), OSRestoreInterrupts (0x8008B088) and func_80091544 are intercepted at their call boundaries; the disable
returns a scripted interrupt state, the restores record their argument, and the callee records its argument. The bl sites are decoded from
the DOL and asserted (0x800916C0 disable; 0x80091758 func_80091544; 0x80091760 and 0x8009177C restores). The four-word table at 0x801EE380 is
filled with zeros, the handle, or random words, with cases where only the handle is present so the all-zero call path occurs. The return value,
the table and the recorded calls are compared in full.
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

NAME = "func_800916A8"
START = 0x800916A8
DISABLE, RESTORE, CALLEE = 0x8008B060, 0x8008B088, 0x80091544
CALLS = {0x800916C0: DISABLE, 0x80091758: CALLEE, 0x80091760: RESTORE, 0x8009177C: RESTORE}
TABLE, TABLE_SIZE = 0x801EE380, 0x10
REPORT = ROOT / "build/research/whole-routine-func-800916a8-verification.json"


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
    state = {"events": [], "interrupts": 0}

    def hook(cpu, address, size, data):
        if address == DISABLE:
            state["events"].append(("disable",))
            cpu.reg_write(UC_PPC_REG_3, state["interrupts"])
        elif address == RESTORE:
            state["events"].append(("restore", cpu.reg_read(UC_PPC_REG_3)))
        elif address == CALLEE:
            state["events"].append(("callee", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x916A8)
    cases = []
    for _ in range(96):
        handle = rng.getrandbits(32) | 1
        table = []
        for _ in range(4):
            choice = rng.random()
            if choice < 0.3:
                table.append(0)
            elif choice < 0.6:
                table.append(handle)
            else:
                table.append(rng.getrandbits(32))
        if rng.random() < 0.3:
            table = [0, 0, 0, 0]
            table[rng.randrange(4)] = handle
        cases.append((handle, table, rng.getrandbits(32), rng.getrandbits(32)))

    def run(machine, start, handle, table, interrupts, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["interrupts"] = interrupts
        cpu.mem_write(TABLE, b"".join(v.to_bytes(4, "big") for v in table))
        cpu.reg_write(UC_PPC_REG_3, handle)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]), bytes(cpu.mem_read(TABLE, TABLE_SIZE)))

    outcomes = {"hit_called": 0, "hit": 0, "miss": 0}
    for index_case, (handle, table, interrupts, seed) in enumerate(cases):
        expected = run(original, START, handle, table, interrupts, seed)
        actual = run(candidate, candidate.symbols[NAME], handle, table, interrupts, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected[0], "actual": actual[0]})
        if expected[0] == 1:
            outcomes["hit_called" if any(e[0] == "callee" for e in expected[1]) else "hit"] += 1
        else:
            outcomes["miss"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800916A8: 96 cases with a random handle, a four-word table of zeros, the handle or random words, and cases where only the handle is present (so the all-zero call path occurs). OSDisableInterrupts, OSRestoreInterrupts and func_80091544 are intercepted with their arguments recorded; all four bl sites are decoded and asserted. The return value, the table and the recorded calls are compared in full. Outcomes: " + json.dumps(outcomes) + ".",
        "dependencies": [
            {"name": "OSDisableInterrupts", "address": hex(DISABLE), "treatment": "decoded from DOL bl at 0x800916C0; intercepted; scripted state"},
            {"name": "func_80091544", "address": hex(CALLEE), "treatment": "decoded from DOL bl at 0x80091758; intercepted; argument compared"},
            {"name": "OSRestoreInterrupts", "address": hex(RESTORE), "treatment": "decoded from DOL bl at 0x80091760 and 0x8009177C; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800916a8.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800916A8 whole-routine comparisons; outcomes {outcomes}")


if __name__ == "__main__":
    main()
