"""Differentially verify the whole original routine func_800CD878 (pointer slot cleanup through a function pointer) against the pristine DOL.

The indirect callee is the word at 0x8025989C (through r13, base 0x802613A0). The fixture points it at a hook address (0x81180000), which is
intercepted: each call records its argument and returns with LR. The object block at 0x81130100 (0x200 bytes) has random words, with the
pointer slots at +0xC and +0x84 (stride 0x14), +0x120 (a gate) and +0x124 (three words) set to zero or to random pointers. The recorded calls
and the object block are compared in full. The routine's return register is the last callee's leftover value and is not compared.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800CD878"
START = 0x800CD878
R13 = 0x802613A0
POINTER = 0x8025989C
HOOK = 0x81180000
OBJECT, OBJECT_SIZE = 0x81130100, 0x200
REPORT = ROOT / "build/research/whole-routine-func-800cd878-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == HOOK:
            state["events"].append(("call", cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x800CD878)
    cases = []
    for _ in range(96):
        slots = {}
        for j in range(6):
            slots[0xC + 0x14 * j] = rng.choice([0, 0, rng.getrandbits(32) | 0x1000])
            slots[0x84 + 0x14 * j] = rng.choice([0, rng.getrandbits(32) | 0x1000])
        gate = rng.choice([0, 1, rng.getrandbits(32)])
        for j in range(3):
            slots[0x124 + 4 * j] = rng.choice([0, rng.getrandbits(32) | 0x1000])
        cases.append((slots, gate, rng.getrandbits(32)))

    def run(machine, start, slots, gate, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        block = bytearray(local.getrandbits(8) for _ in range(OBJECT_SIZE))
        for offset, value in slots.items():
            block[offset:offset + 4] = value.to_bytes(4, "big")
        block[0x120:0x124] = gate.to_bytes(4, "big")
        cpu.mem_write(OBJECT, bytes(block))
        cpu.mem_write(POINTER, HOOK.to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)))

    calls = {"with_calls": 0, "without": 0}
    for index_case, (slots, gate, seed) in enumerate(cases):
        expected = run(original, START, slots, gate, seed)
        actual = run(candidate, candidate.symbols[NAME], slots, gate, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "gate": gate, "expected": expected[0], "actual": actual[0]})
        calls["with_calls" if expected[0] else "without"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800CD878: 96 cases with the pointer slots at +0xC and +0x84 (six each), the gate at +0x120 and the three words at +0x124 each zero or a random pointer. The indirect callee at 0x8025989C is a hook address; every call is recorded in order. The recorded calls and the 0x200-byte object block are compared in full; the return register is not compared (the original leaves the last callee's value there). Call-count cases: " + json.dumps(calls) + ".",
        "dependencies": [
            {"name": "indirect callee (0x8025989C)", "address": hex(HOOK), "treatment": "fixture hook address stored at 0x8025989C; intercepted; argument recorded"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800cd878.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800CD878 whole-routine comparisons; call cases {calls}")


if __name__ == "__main__":
    main()
