"""Differentially verify the whole original routines func_800B28F4 and func_800B5A90 (allocation setup) against the DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_5, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

PSR_MALLOC, MEMSET = 0x800B9E80, 0x80082874
ALLOC_BASE = 0x81360000
ROUTINES = {"func_800B28F4": 0x800B28F4, "func_800B5A90": 0x800B5A90}
COUNT_ADDR = {"func_800B28F4": 0x801888EC, "func_800B5A90": 0x801888D0}
WINDOWS = ((0x801886A0, 0x20), (0x80187730, 0x10), (0x80188730, 0x10), (0x801888C0, 0x40))
REPORT = ROOT / "build/research/whole-routine-func-800b28f4-verification.json"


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


def setup(machine, name, count, initial_words, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    for address, size in WINDOWS:
        cpu.mem_write(address, bytes(initial_words[(address, i)] for i in range(size)))
    cpu.mem_write(COUNT_ADDR[name], struct.pack(">I", count))
    cpu.mem_write(ALLOC_BASE, bytes(rng.getrandbits(8) for _ in range(0x3000)))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    for site in (0x800B2924, 0x800B293C, 0x800B5AC8):
        if branch_target(dol, site) != PSR_MALLOC:
            raise AssertionError({"PSR_Malloc target mismatch": hex(site)})
    if branch_target(dol, 0x800B5ADC) != MEMSET:
        raise AssertionError("memset target mismatch")

    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    originals = {n: PowerPCMachine(dol, {f"orig_{n}": (a, "gpr")}) for n, a in ROUTINES.items()}
    candidate = PowerPCMachine(dol, {n: (0, None) for n in ROUTINES}, elf=elf)
    state = {"events": [], "next_alloc": 0}

    def hook(cpu, address, size, data):
        if address == PSR_MALLOC:
            index = state["next_alloc"]
            state["next_alloc"] += 1
            args = (cpu.reg_read(UC_PPC_REG_0 + 3), cpu.reg_read(UC_PPC_REG_0 + 4), cpu.reg_read(UC_PPC_REG_0 + 5))
            state["events"].append(("malloc",) + args)
            cpu.reg_write(UC_PPC_REG_0 + 3, ALLOC_BASE + index * 0x1000)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in list(originals.values()) + [candidate]:
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xB28F4)
    cases = []
    for name in ROUTINES:
        for count in (0, 1, 2, 3):
            for _ in range(8):
                words = {(a, i): rng.getrandbits(8) for a, s in WINDOWS for i in range(s)}
                cases.append((name, count, words, rng.getrandbits(32)))

    for name, count, words, seed in cases:
        for mach in (originals[name], candidate):
            state["events"] = []
            state["next_alloc"] = 0
        setup(originals[name], name, count, words, seed)
        originals[name].cpu.ctl_flush_tb()
        originals[name].cpu.emu_start(ROUTINES[name], STOP, count=200000)
        if originals[name].cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"routine": name, "reason": "original did not return"})
        expected = (list(state["events"]),
                    [bytes(originals[name].cpu.mem_read(a, s)) for a, s in WINDOWS],
                    bytes(originals[name].cpu.mem_read(ALLOC_BASE, 0x3000)))

        state["events"] = []
        state["next_alloc"] = 0
        setup(candidate, name, count, words, seed)
        candidate.cpu.emu_start(candidate.symbols[name], STOP, count=200000)
        actual = (list(state["events"]),
                  [bytes(candidate.cpu.mem_read(a, s)) for a, s in WINDOWS],
                  bytes(candidate.cpu.mem_read(ALLOC_BASE, 0x3000)))
        if actual != expected:
            raise AssertionError({"routine": name, "count": count, "expected": expected[0],
                                  "actual": actual[0], "windows_equal": actual[1] == expected[1],
                                  "alloc_equal": actual[2] == expected[2]})

    counts = {n: sum(1 for c in cases if c[0] == n) for n in ROUTINES}
    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": counts, "dol_sha1": dol.sha1,
        "address": {n: hex(a) for n, a in ROUTINES.items()}, "routes": ["return via LR"],
        "scope": "Whole-routine differential checks of func_800B28F4 and func_800B5A90: the count words (0..3) drive the allocations. PSR_Malloc (0x800B9E80) is intercepted with its three arguments recorded and a controlled pointer into a mapped arena; the SDK memset (0x80082874) runs from the DOL in both executions. Event sequences, the global windows around 0x801886A8, 0x80187738, 0x80188734 and the count words, and the full arena are compared.",
        "dependencies": [
            {"name": "PSR_Malloc", "address": hex(PSR_MALLOC), "treatment": "decoded from the DOL bl sites 0x800B2924, 0x800B293C and 0x800B5AC8; intercepted; arguments compared; controlled pointer"},
            {"name": "memset", "address": hex(MEMSET), "treatment": "decoded from the DOL bl at 0x800B5ADC; executed from the pristine DOL"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b28f4.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {sum(counts.values())} pristine-DOL func_800B28F4/func_800B5A90 whole-routine comparisons")


if __name__ == "__main__":
    main()
