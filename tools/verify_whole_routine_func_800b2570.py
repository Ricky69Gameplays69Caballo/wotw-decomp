"""Differentially verify the whole original routine func_800B2570 (threshold clear over a 12-byte-entry table)
against the pristine DOL.

func_800B9AF8 is intercepted at its call boundary; its argument is compared. The globals and the table region are
compared in full after each run.
"""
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

NAME = "func_800B2570"
START = 0x800B2570
REPORT_CALL = 0x800B2580
REPORT = 0x800B9AF8
THRESHOLD = 0x80188876
COUNT = 0x8018867C
TABLE_PTR = 0x80188690
TABLE_BASE = 0x81020000
TABLE_BYTES = 12 * 16
GLOBAL_BLOCK = 0x80188670
GLOBAL_SIZE = 0x30
REPORT_PATH = ROOT / "build/research/whole-routine-func-800b2570-verification.json"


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
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, REPORT_CALL) != REPORT:
        raise AssertionError({"call target": hex(branch_target(dol, REPORT_CALL))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address != REPORT:
            return
        state["events"].append(("report", cpu.reg_read(UC_PPC_REG_3)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xB2570)
    thresholds = [0, 1, 2, 0x7FFF, 0xFFFF]
    counts = [-3, -1, 0, 1, 2, 5, 16]
    cases = []
    for threshold in thresholds:
        for count in counts:
            cases.append((threshold, count, rng.getrandbits(32)))
    cases += [(rng.getrandbits(16), rng.randrange(-2, 17), rng.getrandbits(32)) for _ in range(256)]

    def run(machine, start, threshold, count, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        table = bytearray(local.getrandbits(8) for _ in range(TABLE_BYTES))
        for entry in range(16):
            if local.random() < 0.5:
                struct.pack_into(">H", table, entry * 12, local.choice([0, 1, 2, 0x10, 0x7FFF, 0xFFFF, local.getrandbits(16)]))
        cpu.mem_write(GLOBAL_BLOCK, bytes(local.getrandbits(8) for _ in range(GLOBAL_SIZE)))
        cpu.mem_write(THRESHOLD, struct.pack(">H", threshold))
        cpu.mem_write(COUNT, struct.pack(">i", count))
        cpu.mem_write(TABLE_PTR, struct.pack(">I", TABLE_BASE))
        cpu.mem_write(TABLE_BASE, bytes(table))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(GLOBAL_BLOCK, GLOBAL_SIZE)),
                bytes(cpu.mem_read(TABLE_BASE, TABLE_BYTES)))

    for index, (threshold, count, seed) in enumerate(cases):
        expected = run(original, START, threshold, count, seed)
        actual = run(candidate, candidate.symbols[NAME], threshold, count, seed)
        if actual != expected:
            raise AssertionError({"case": index, "threshold": threshold, "count": count,
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B2570: the func_800B9AF8(0) call is intercepted at 0x800B9AF8 with its argument compared; the threshold halfword (0x80188876), the count (0x8018867C), the table pointer (0x80188690) and a 16-entry table at 0x81020000 with 12-byte stride are randomized, including zero, negative and boundary counts, and the 0x30-byte global block is compared in full with the table.",
        "dependencies": [
            {"name": "func_800B9AF8", "address": hex(REPORT), "treatment": "decoded from the DOL bl at 0x800B2580; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b2570.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B2570 whole-routine comparisons")


if __name__ == "__main__":
    main()
