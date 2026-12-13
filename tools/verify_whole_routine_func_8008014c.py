"""Differentially verify the whole original routine func_8008014C (MMIO write and counter update, then two calls) against the
pristine DOL.

func_800800F0 and func_8007FBFC are intercepted as void calls (ordered). func_8007FC4C is intercepted and its two
arguments recorded. The hardware page 0xCC000000 is mapped as ordinary memory; the 0xCC003000 word and the globals
0x801ED384..0x801ED390 are compared after each run. MMIO hardware behavior is not modeled.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8008014C"
START = 0x8008014C
CALLS = {0x80080174: 0x800800F0, 0x800801B4: 0x8007FBFC, 0x800801C0: 0x8007FC4C}
F0, FBFC, FC4C = 0x800800F0, 0x8007FBFC, 0x8007FC4C
HW_BASE, HW_SIZE = 0xCC000000, 0x10000
GLOBALS, GLOBAL_SIZE = 0x801ED384, 0x0C
REPORT = ROOT / "build/research/whole-routine-func-8008014c-verification.json"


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
    for machine in (original, candidate):
        machine.cpu.mem_map(HW_BASE, HW_SIZE)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == F0:
            state["events"].append(("f0",))
        elif address == FBFC:
            state["events"].append(("fbfc",))
        elif address == FC4C:
            state["events"].append(("fc4c", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8014C)
    cases = []
    for _ in range(96):
        a = rng.getrandbits(32)
        b = rng.choice([0, 0, 1, 2, rng.getrandbits(32)])
        c = rng.getrandbits(32)
        cases.append((a, b, c, rng.getrandbits(32)))

    def run(machine, start, a, b, c, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(GLOBALS, struct.pack(">III", a, b, c))
        cpu.mem_write(GLOBALS + 12, bytes(local.getrandbits(8) for _ in range(4)))
        cpu.mem_write(0xCC003000, bytes(4))
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(GLOBALS, GLOBAL_SIZE)),
                bytes(cpu.mem_read(0xCC003000, 4)))

    for index, (a, b, c, seed) in enumerate(cases):
        expected = run(original, START, a, b, c, seed)
        actual = run(candidate, candidate.symbols[NAME], a, b, c, seed)
        if actual != expected:
            raise AssertionError({"case": index, "a": hex(a), "b": hex(b), "expected": expected[0],
                "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8008014C: 96 cases with random globals and both branches of the b counter. func_800800F0 and func_8007FBFC are intercepted as void calls; func_8007FC4C is intercepted with its two arguments compared. The 0xCC003000 word (page mapped as ordinary memory; hardware effects not modeled) and the globals 0x801ED384..0x801ED390 are compared in full.",
        "dependencies": [
            {"name": "func_800800F0", "address": hex(F0), "treatment": "decoded from the DOL bl at 0x80080174; intercepted; ordered call compared"},
            {"name": "func_8007FBFC", "address": hex(FBFC), "treatment": "decoded from the DOL bl at 0x800801B4; intercepted; ordered call compared"},
            {"name": "func_8007FC4C", "address": hex(FC4C), "treatment": "decoded from the DOL bl at 0x800801C0; intercepted; two arguments compared"},
            {"name": "hardware page 0xCC000000", "address": hex(HW_BASE), "treatment": "mapped as ordinary memory; MMIO effects not modeled"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8008014c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8008014C whole-routine comparisons")


if __name__ == "__main__":
    main()
