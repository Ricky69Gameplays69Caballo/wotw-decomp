"""Differentially verify the whole original routine func_800C21D4 against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C21D4"
START = 0x800C21D4
BLOCK = 0x80204970
CALLEE, CALL_SITES = 0x800CCF84, (0x800C220C, 0x800C222C)
P1, O1, P2, O2 = 0x81360000, 0x81361000, 0x81362000, 0x81363000
SDA_WORD, SDA_SITE = 0x80259730, 0x800C5890
REPORT = ROOT / "build/research/whole-routine-func-800c21d4-verification.json"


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


def setup(machine, rng_seed, c4, c8):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(rng_seed)
    cpu.mem_write(BLOCK + 0xB4, struct.pack(">I", P1))
    cpu.mem_write(BLOCK + 0xB8, struct.pack(">I", P2))
    cpu.mem_write(P1 + 4, struct.pack(">I", O1))
    cpu.mem_write(P2 + 4, struct.pack(">I", O2))
    cpu.mem_write(BLOCK + 0xC4, bytes([c4]))
    cpu.mem_write(BLOCK + 0xC8, bytes([c8]))
    cpu.mem_write(O1, bytes(rng.getrandbits(8) for _ in range(0x20)))
    cpu.mem_write(O2, bytes(rng.getrandbits(8) for _ in range(0x20)))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    for site in CALL_SITES:
        if branch_target(dol, site) != CALLEE:
            raise AssertionError({"call target mismatch": hex(site)})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address != CALLEE:
            return
        record = cpu.reg_read(UC_PPC_REG_0 + 4)
        halves = struct.unpack(">HHH", bytes(cpu.mem_read(record, 6)))
        state["events"].append(("ccf84", cpu.reg_read(UC_PPC_REG_0 + 3), halves))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xC21D4)
    cases = []
    for c4 in (0, 1, 0x7F, 0xFF, rng.getrandbits(8)):
        for c8 in (0, 2, 0x80, rng.getrandbits(8)):
            cases.append((rng.getrandbits(32), c4, c8))

    for seed, c4, c8 in cases:
        state["events"] = []
        setup(original, seed, c4, c8)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": [c4, c8], "reason": "original did not return"})
        expected = list(state["events"])
        expected_block = bytes(original.cpu.mem_read(BLOCK, 0x100))

        state["events"] = []
        setup(candidate, seed, c4, c8)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = list(state["events"])
        actual_block = bytes(candidate.cpu.mem_read(BLOCK, 0x100))
        if actual != expected or actual_block != expected_block:
            raise AssertionError({"case": [c4, c8], "expected": expected, "actual": actual,
                                  "block_equal": actual_block == expected_block})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C21D4: two calls to func_800CCF84 (intercepted at its entry; the object pointer and the three halfwords read from the stack record are recorded and compared in order). The object pointers come from the pointer chains at 0x80204970+0xB4 and +0xB8 (+4); the record's first halfword comes from the bytes at +0xC4 and +0xC8. The 0x100-byte global block is compared.",
        "dependencies": [{"name": "func_800CCF84", "address": hex(CALLEE),
            "treatment": "decoded from the DOL bl sites 0x800C220C and 0x800C222C; intercepted; record contents and object pointer compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c21d4.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C21D4 whole-routine comparisons")


if __name__ == "__main__":
    main()
