"""Differentially verify the whole original routine func_800B5B04 (counter-based entry allocator) against the DOL."""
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

NAME = "func_800B5B04"
START = 0x800B5B04
REPORT_CALL, REPORT = 0x800B5B50, 0x800B9E08
COUNTER, COUNT, BASE = 0x80188734, 0x801888D0, 0x80188738
ARENA = 0x81360000
REPORT_FILE = ROOT / "build/research/whole-routine-func-800b5b04-verification.json"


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


def setup(machine, counter, count, arena_bytes):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(COUNTER, struct.pack(">I", counter))
    cpu.mem_write(COUNT, struct.pack(">I", count))
    cpu.mem_write(BASE, struct.pack(">I", ARENA))
    cpu.mem_write(ARENA, arena_bytes)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, REPORT_CALL) != REPORT:
        raise AssertionError("func_800B9E08 call target mismatch")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == REPORT:
            state["events"].append(("report", cpu.reg_read(UC_PPC_REG_0 + 3)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x5B04)
    cases = []
    for counter in (0, 1, 2, 3, 5):
        for count in (0, 1, 2, 3, 4, 5):
            for _ in range(3):
                cases.append((counter, count, bytes(rng.getrandbits(8) for _ in range(0x800))))

    for counter, count, arena_bytes in cases:
        state["events"] = []
        setup(original, counter, count, arena_bytes)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": [counter, count], "reason": "original did not return"})
        expected = (original.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                    struct.unpack(">I", bytes(original.cpu.mem_read(COUNTER, 4)))[0],
                    bytes(original.cpu.mem_read(ARENA, 0x800)))

        state["events"] = []
        setup(candidate, counter, count, arena_bytes)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = (candidate.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                  struct.unpack(">I", bytes(candidate.cpu.mem_read(COUNTER, 4)))[0],
                  bytes(candidate.cpu.mem_read(ARENA, 0x800)))
        if actual != expected:
            raise AssertionError({"case": [counter, count], "expected_return": hex(expected[0]),
                                  "actual_return": hex(actual[0]), "events": [expected[1], actual[1]],
                                  "counter": [expected[2], actual[2]], "arena_equal": actual[3] == expected[3]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B5B04: the counter at 0x80188734 and the count at 0x801888D0 select the entry path (counter < count) or the report path (func_800B9E08 with 0x13, intercepted, argument compared). The base pointer is set to a mapped arena; the entry halfword, the updated counter, the returned pointer, and the 0x800-byte arena are compared.",
        "dependencies": [{"name": "func_800B9E08", "address": hex(REPORT),
            "treatment": "decoded from the DOL bl at 0x800B5B50; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b5b04.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT_FILE.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B5B04 whole-routine comparisons")


if __name__ == "__main__":
    main()
