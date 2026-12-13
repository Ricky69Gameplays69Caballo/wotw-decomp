"""Differentially verify the whole original routine func_8008027C (device wait, MMIO write and cursor chunk) against the pristine DOL.

func_8007F67C (device status poll), func_800800F0, func_8007FBFC and func_8007FCBC are intercepted at their DOL call sites
(0x80080298, 0x800802B4, 0x800802F8 and 0x80080304, decoded and asserted). The status poll returns a scripted sequence: zero for
a random number of polls, then a nonzero value; once the script is exhausted it returns 1, so the wait always ends. The MMIO page
0xCC000000 is mapped as plain memory so the 0xCC003000 write is observed. The three globals at 0x801ED384, 0x801ED388 and
0x801ED38C, the MMIO word, and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8008027C"
START = 0x8008027C
POLL, RESET, FINISH, RESULT = 0x8007F67C, 0x800800F0, 0x8007FBFC, 0x8007FCBC
CALLS = {0x80080298: POLL, 0x800802B4: RESET, 0x800802F8: FINISH, 0x80080304: RESULT}
MMIO_PAGE, MMIO_SIZE, MMIO_WORD = 0xCC000000, 0x10000, 0xCC003000
CURSOR, COUNTER, SPARE = 0x801ED384, 0x801ED388, 0x801ED38C
REPORT = ROOT / "build/research/whole-routine-func-8008027c-verification.json"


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
        machine.cpu.mem_map(MMIO_PAGE, MMIO_SIZE)
    state = {"events": [], "polls": []}

    def hook(cpu, address, size, data):
        if address == POLL:
            value = state["polls"].pop(0) if state["polls"] else 1
            state["events"].append(("poll", value))
            cpu.reg_write(UC_PPC_REG_3, value)
        elif address == RESET:
            state["events"].append(("reset",))
        elif address == FINISH:
            state["events"].append(("finish",))
        elif address == RESULT:
            state["events"].append(("result", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8027C)
    cases = []
    for _ in range(96):
        polls = [0] * rng.randrange(0, 3) + [rng.randrange(1, 1 << 32)]
        counter = rng.choice([0, 0, 1, 2, rng.randrange(0, 1 << 32)])
        cursor = rng.getrandbits(32) & ~3
        spare = rng.getrandbits(32)
        cases.append((polls, counter, cursor, spare, rng.getrandbits(32)))

    def run(machine, start, polls, counter, cursor, spare, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["polls"] = list(polls)
        cpu.mem_write(CURSOR, cursor.to_bytes(4, "big"))
        cpu.mem_write(COUNTER, counter.to_bytes(4, "big"))
        cpu.mem_write(SPARE, spare.to_bytes(4, "big"))
        cpu.mem_write(MMIO_WORD, local.getrandbits(32).to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(CURSOR, 4)), bytes(cpu.mem_read(COUNTER, 4)),
            bytes(cpu.mem_read(SPARE, 4)), bytes(cpu.mem_read(MMIO_WORD, 4)))

    branches = {"counter": 0, "spare": 0}
    for index_case, (polls, counter, cursor, spare, seed) in enumerate(cases):
        expected = run(original, START, polls, counter, cursor, spare, seed)
        actual = run(candidate, candidate.symbols[NAME], polls, counter, cursor, spare, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "counter": counter, "expected": expected[0], "actual": actual[0]})
        branches["counter" if counter != 0 else "spare"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8008027C: 96 cases with 1 to 3 scripted device polls (zero, then nonzero), counter zero and nonzero (both chunk paths), and random cursor and spare words. The 0xCC003000 MMIO word is mapped as plain memory. Four callees are intercepted with ordered arguments compared. The three globals, the MMIO word and the recorded calls are compared in full. Branch counts: " + json.dumps(branches) + ".",
        "dependencies": [
            {"name": "func_8007F67C", "address": hex(POLL), "treatment": "decoded from DOL bl at 0x80080298; intercepted; scripted polls"},
            {"name": "func_800800F0", "address": hex(RESET), "treatment": "decoded from DOL bl at 0x800802B4; intercepted"},
            {"name": "func_8007FBFC", "address": hex(FINISH), "treatment": "decoded from DOL bl at 0x800802F8; intercepted"},
            {"name": "func_8007FCBC", "address": hex(RESULT), "treatment": "decoded from DOL bl at 0x80080304; intercepted; two arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8008027c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8008027C whole-routine comparisons; branches {branches}")


if __name__ == "__main__":
    main()
