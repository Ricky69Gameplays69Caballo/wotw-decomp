"""Differentially verify the whole original routine func_80080E08 (mode-selected flag bytes with two callees) against the pristine DOL.

func_80080894 and func_800808B4 are intercepted at their call boundaries (both verified routines); the recorded events name which
was called. The bl sites are decoded from the DOL and asserted: 0x80080E7C (func_80080894) and 0x80080E90 (func_800808B4). The
precondition word at 0x80183D00 is 0xFFFF8000 in about 70% of cases. The modes cover 0, 1, 2, 3 and other values (including
negative). The flag bytes at 0x801ED410 and 0x801ED411 are random per case. The return value, the two flag bytes, the precondition
word and the recorded calls are compared in full.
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

NAME = "func_80080E08"
START = 0x80080E08
CALLEE_A, CALLEE_B = 0x80080894, 0x800808B4
CALLS = {0x80080E7C: CALLEE_A, 0x80080E90: CALLEE_B}
PRECONDITION, FLAG_A, FLAG_B = 0x80183D00, 0x801ED410, 0x801ED411
REPORT = ROOT / "build/research/whole-routine-func-80080e08-verification.json"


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
        if address == CALLEE_A:
            state["events"].append(("a",))
        elif address == CALLEE_B:
            state["events"].append(("b",))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x80E08)
    cases = []
    for _ in range(96):
        precondition = 0xFFFF8000 if rng.random() < 0.7 else rng.getrandbits(32)
        mode = rng.choice([0, 1, 2, 3, 2, 3, 4, rng.getrandbits(32)])
        cases.append((precondition, mode, rng.getrandbits(8), rng.getrandbits(8)))

    def run(machine, start, precondition, mode, flag_a, flag_b):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        cpu.mem_write(PRECONDITION, precondition.to_bytes(4, "big"))
        cpu.mem_write(FLAG_A, bytes([flag_a]))
        cpu.mem_write(FLAG_B, bytes([flag_b]))
        cpu.reg_write(UC_PPC_REG_3, mode)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]),
            bytes(cpu.mem_read(FLAG_A, 1)), bytes(cpu.mem_read(FLAG_B, 1)), bytes(cpu.mem_read(PRECONDITION, 4)))

    branches = {"precondition_fails": 0, "called_a": 0, "called_b": 0}
    for index_case, (precondition, mode, flag_a, flag_b) in enumerate(cases):
        expected = run(original, START, precondition, mode, flag_a, flag_b)
        actual = run(candidate, candidate.symbols[NAME], precondition, mode, flag_a, flag_b)
        if actual != expected:
            raise AssertionError({"case": index_case, "mode": mode, "expected": expected[0], "actual": actual[0]})
        if precondition != 0xFFFF8000:
            branches["precondition_fails"] += 1
        elif mode == 2:
            branches["called_a"] += 1
        elif mode == 3:
            branches["called_b"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_80080E08: 96 cases with the precondition word 0xFFFF8000 (about 70%) or random, modes 0 to 3 and other values including a random word, and random flag bytes. func_80080894 and func_800808B4 are intercepted and their calls are recorded in order. The bl sites are decoded and asserted. The return value, the two flag bytes, the precondition word and the recorded calls are compared in full. Branch counts: " + json.dumps(branches) + ".",
        "dependencies": [
            {"name": "func_80080894", "address": hex(CALLEE_A), "treatment": "decoded from DOL bl at 0x80080E7C; intercepted; call recorded"},
            {"name": "func_800808B4", "address": hex(CALLEE_B), "treatment": "decoded from DOL bl at 0x80080E90; intercepted; call recorded"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_80080e08.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_80080E08 whole-routine comparisons; branches {branches}")


if __name__ == "__main__":
    main()
