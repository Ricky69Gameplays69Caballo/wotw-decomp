"""Differentially verify the whole original routine func_800BF340 against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BF340"
START = 0x800BF340
COUNT, CLEARED = 0x80259700, 0x80259704
TABLE = 0x80255078 + 0x304
CALL_SITES = {0x800BF380: 0x800BD340, 0x800BF388: 0x800BF728}
SDA_SITE = 0x800BF34C
REPORT = ROOT / "build/research/whole-routine-func-800bf340-verification.json"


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
    for site, target in CALL_SITES.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target mismatch": hex(site)})
    word = struct.unpack(">I", dol.read(SDA_SITE, 4))[0]
    offset = word & 0xFFFF
    offset = offset - 0x10000 if offset & 0x8000 else offset
    r13_value = COUNT - offset

    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}
    targets = {v: k for k, v in CALL_SITES.items()}

    def hook(cpu, address, size, data):
        if address in targets:
            state["events"].append(hex(address))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    def setup(machine, count, table_entry_for_index):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(COUNT, struct.pack(">I", count))
        cpu.mem_write(CLEARED, struct.pack(">I", 0xA5A5A5A5))
        if count != 0:
            cpu.mem_write(TABLE + (count - 1) * 0x338, struct.pack(">I", table_entry_for_index))
        cpu.reg_write(UC_PPC_REG_13, r13_value)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)

    rng = random.Random(0xBF340)
    counts = [0, 1, 2, 3, 5, rng.randrange(1, 9)]
    entries = [0, 0x80001234, rng.getrandbits(32) | 1]
    cases = [(c, e) for c in counts for e in entries]
    cases += [(rng.randrange(0, 8), rng.choice(entries)) for _ in range(64)]

    for count, entry in cases:
        state["events"] = []
        setup(original, count, entry)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": [count, entry], "reason": "original did not return"})
        expected = (list(state["events"]), bytes(original.cpu.mem_read(CLEARED, 4)))

        state["events"] = []
        setup(candidate, count, entry)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = (list(state["events"]), bytes(candidate.cpu.mem_read(CLEARED, 4)))
        if actual != expected:
            raise AssertionError({"case": [count, entry], "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BF340: the small-data count at 0x80259700 (aligned through r13) selects a zero path (clears the word at 0x80259704) or a table lookup at 0x80255078+0x304+(count-1)*0x338 whose null or nonnull value selects func_800BF728 or func_800BD340. Both callees are intercepted; the event sequence and the cleared word are compared.",
        "dependencies": [
            {"name": "func_800BD340", "address": "0x800bd340", "treatment": "decoded from the DOL bl at 0x800BF380; intercepted; event compared"},
            {"name": "func_800BF728", "address": "0x800bf728", "treatment": "decoded from the DOL bl at 0x800BF388; intercepted; event compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bf340.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BF340 whole-routine comparisons")


if __name__ == "__main__":
    main()
