"""Differentially verify the whole original routine func_80080D8C (conditional reset and exception-handler install)
against the pristine DOL.

func_800808B4 and __OSSetExceptionHandler are intercepted at their call boundaries; the handler call's ordered
arguments are compared. The status word and the reset block (0x801ED3C0..0x801ED420) are compared in full.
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

NAME = "func_80080D8C"
START = 0x80080D8C
CALLS = {0x80080DE4: 0x800808B4, 0x80080DF4: 0x80088E08}
STATUS = 0x80183D00
BLOCK, BLOCK_SIZE = 0x801ED3C0, 0x60
REPORT = ROOT / "build/research/whole-routine-func-80080d8c-verification.json"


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
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == 0x800808B4:
            state["events"].append(("init_helper",))
        elif address == 0x80088E08:
            state["events"].append(("set_exception_handler", cpu.reg_read(UC_PPC_REG_3),
                cpu.reg_read(UC_PPC_REG_4)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x80D8C)
    cases = []
    for _ in range(96):
        status = 0xFFFF8000 if rng.random() < 0.6 else rng.choice([0, 1, 0xFFFF8001, 0x7FFF8000, rng.getrandbits(32)])
        seed = rng.getrandbits(32)
        cases.append((status, seed))

    def run(machine, start, status, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(STATUS, struct.pack(">I", status))
        cpu.mem_write(BLOCK, bytes(local.getrandbits(8) for _ in range(BLOCK_SIZE)))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(STATUS, 4)), bytes(cpu.mem_read(BLOCK, BLOCK_SIZE)))

    for index, (status, seed) in enumerate(cases):
        expected = run(original, START, status, seed)
        actual = run(candidate, candidate.symbols[NAME], status, seed)
        if actual != expected:
            raise AssertionError({"case": index, "status": hex(status), "expected": expected[0],
                "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_80080D8C: 96 cases with the status word equal to 0xFFFF8000 (60%) and other values. func_800808B4 and __OSSetExceptionHandler (0x80088E08) are intercepted; the handler call's vector and handler arguments (2, 0x80080A44) are compared. The status word and the 96-byte reset block at 0x801ED3C0 are compared in full, including the skipped path.",
        "dependencies": [
            {"name": "func_800808B4", "address": hex(0x800808B4), "treatment": "decoded from the DOL bl at 0x80080DE4; intercepted; call compared"},
            {"name": "__OSSetExceptionHandler", "address": hex(0x80088E08), "treatment": "decoded from the DOL bl at 0x80080DF4; intercepted; vector and handler arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_80080d8c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_80080D8C whole-routine comparisons")


if __name__ == "__main__":
    main()
