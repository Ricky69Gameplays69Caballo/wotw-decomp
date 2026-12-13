"""Differentially verify the whole original routine func_800826D0 against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800826D0"
START = 0x800826D0
CALL_SITE, CALLEE = 0x8008270C, 0x80083524
OBJECT = 0x81350000
REPORT = ROOT / "build/research/whole-routine-func-800826d0-verification.json"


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


def setup(machine, arg, seed, r13_value):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(OBJECT, bytes(rng.getrandbits(8) for _ in range(0x20)))
    cpu.reg_write(UC_PPC_REG_13, r13_value)
    cpu.reg_write(UC_PPC_REG_3, arg)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, CALL_SITE) != CALLEE:
        raise AssertionError("callee target mismatch")
    # The small-data load at 0x800826DC is "lwz r10, off(r13)"; align r13 so it reads 0x802594CC.
    sda_word = struct.unpack(">I", dol.read(0x800826DC, 4))[0]
    sda_offset = (sda_word & 0xFFFF) - 0x10000 if (sda_word & 0x8000) else (sda_word & 0xFFFF)
    r13_value = 0x802594CC - sda_offset

    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "target": OBJECT + 0x10}

    def hook(cpu, address, size, data):
        if address != CALLEE:
            return
        record = cpu.reg_read(UC_PPC_REG_0 + 3)
        raw = bytes(cpu.mem_read(record, 0x18))
        # Compare every field except the uninitialized word at offset 4.
        visible = raw[:4] + raw[8:]
        state["events"].append(visible.hex())
        # The callee may replace the target pointer; keep it inside mapped memory.
        cpu.mem_write(record, struct.pack(">I", state["target"]))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x826D0)
    args = [OBJECT, OBJECT + 0x10, OBJECT + 0x1F, 0x81350040, rng.randrange(0x81340000, 0x81380000)]
    targets = [OBJECT + 0x10, OBJECT + 0x3, OBJECT + 0x1F]
    cases = []
    for arg in args:
        for target in targets:
            for seed in range(4):
                cases.append((arg, target, seed))

    for arg, target, seed in cases:
        state["target"] = target
        state["events"] = []
        setup(original, arg, seed, r13_value)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": [hex(arg), hex(target)], "reason": "original did not return"})
        expected = (list(state["events"]), bytes(original.cpu.mem_read(OBJECT, 0x20)))

        state["events"] = []
        setup(candidate, arg, seed, r13_value)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = (list(state["events"]), bytes(candidate.cpu.mem_read(OBJECT, 0x20)))
        if actual != expected:
            raise AssertionError({"case": [hex(arg), hex(target)], "expected": expected[0],
                                  "actual": actual[0], "object": [expected[1].hex(), actual[1].hex()]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800826D0: the local record passed to func_80083524 (0x80083524, intercepted) is compared field by field except the uninitialized word at offset 4; the callee rewrites the first word to a controlled mapped target; the byte cleared through that pointer is compared in the 32-byte object block. The small-data copy into a frame slot is not observable and is not modeled.",
        "dependencies": [{"name": "func_80083524", "address": hex(CALLEE),
            "treatment": "decoded from the DOL bl at 0x8008270C; intercepted at the call boundary; record contents compared; controlled rewrite of the first word"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800826d0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800826D0 whole-routine comparisons")


if __name__ == "__main__":
    main()
