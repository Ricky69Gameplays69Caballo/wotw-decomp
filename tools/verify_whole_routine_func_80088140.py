"""Differentially verify the whole 204-byte span listed for func_80088140 against the pristine DOL.

The span holds three routines: func_80088140 (indirect-call thunk through the word at 0x801843A4), func_8008816C (installs 0x800881A0 in that
word and calls it) and the routine at 0x800881A0 (lazy init of the record at 0x801ED5C8 with the real memset at 0x80082874, decoded from the bl
at 0x800881E0). The thunk's target is a dummy address that is intercepted (scripted return); the other two run the real DOL code for their
callees. Return values and all touched memory are compared for every routine.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

ROUTINES = {"func_80088140": 0x80088140, "func_8008816C": 0x8008816C, "func_800881A0": 0x800881A0}
POINTER = 0x801843A4
RECORD = 0x801ED5C8
DUMMY = 0x80500000
MEMSET, MEMSET_SITE = 0x80082874, 0x800881E0
REPORT = ROOT / "build/research/whole-routine-func-80088140-verification.json"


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
    if branch_target(dol, MEMSET_SITE) != MEMSET:
        raise AssertionError({"call target": hex(branch_target(dol, MEMSET_SITE))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {name: (address, "gpr") for name, address in ROUTINES.items()})
    candidate = PowerPCMachine(dol, {name: (0, None) for name in ROUTINES}, elf=elf)
    state = {"events": [], "value": 0}

    def hook(cpu, address, size, data):
        if address == DUMMY:
            state["events"].append("dummy called")
            cpu.reg_write(UC_PPC_REG_3, state["value"])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    counts = {}
    for name, address in ROUTINES.items():
        rng = random.Random(address)
        cases = [rng.getrandbits(32) for _ in range(96)]

        def run(machine, start, seed):
            local = random.Random(seed)
            cpu = machine.cpu
            for i in range(32):
                cpu.reg_write(UC_PPC_REG_0 + i, 0)
            cpu.mem_write(RECORD, bytes(local.getrandbits(8) for _ in range(0x40)))
            if local.random() < 0.5:
                cpu.mem_write(RECORD + 0x10, bytes(4))
            cpu.mem_write(POINTER, struct.pack(">I", DUMMY if name == "func_80088140" else local.getrandbits(32)))
            state["events"] = []
            state["value"] = local.getrandbits(32)
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.ctl_flush_tb()
            cpu.emu_start(start, STOP, count=100000)
            if cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"reason": "did not return"})
            return cpu.reg_read(UC_PPC_REG_3), list(state["events"]), bytes(cpu.mem_read(RECORD, 0x40)), bytes(cpu.mem_read(POINTER, 4))

        for index_case, seed in enumerate(cases):
            expected = run(original, address, seed)
            actual = run(candidate, candidate.symbols[name], seed)
            if actual != expected:
                raise AssertionError({"routine": name, "case": index_case, "expected": expected, "actual": actual})
        counts[name] = len(cases)

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": dict(counts), "per_routine_cases": counts,
        "dol_sha1": dol.sha1, "address": hex(0x80088140), "routes": ["return via LR"],
        "scope": "Whole-span differential check of the 204 bytes listed for func_80088140 (0x80088140..0x8008820C): the indirect-call thunk, func_8008816C and the routine at 0x800881A0, 96 random cases each. The thunk's target is an intercepted dummy; the other routines run real callees (memset). Return values, the 0x40-byte record at 0x801ED5C8 and the pointer word at 0x801843A4 are compared.",
        "dependencies": [{"name": "memset", "address": hex(MEMSET), "treatment": "real DOL code; bl site 0x800881E0 decoded"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_80088140.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {sum(counts.values())} pristine-DOL whole-span comparisons (func_80088140 span)")


if __name__ == "__main__":
    main()
