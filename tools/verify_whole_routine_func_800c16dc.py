"""Differentially verify the whole original routine func_800C16DC against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C16DC"
START, CALL_SITE, CALLEE, SDA_SITE = 0x800C16DC, 0x800C170C, 0x800C03A8, 0x800C16EC
SDA_WORD = 0x80259730
OBJECT = 0x81350000
REPORT = ROOT / "build/research/whole-routine-func-800c16dc-verification.json"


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


def sda_offset(dol, address):
    word = struct.unpack(">I", dol.read(address, 4))[0]
    if ((word >> 16) & 31) != 13:
        raise AssertionError("not an r13-relative access")
    value = word & 0xFFFF
    return value - 0x10000 if value & 0x8000 else value


def setup(machine, r13_value, flag, argument, object_bytes):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(SDA_WORD, struct.pack(">I", flag))
    cpu.mem_write(OBJECT, object_bytes)
    cpu.reg_write(UC_PPC_REG_13, r13_value)
    cpu.reg_write(UC_PPC_REG_3, argument)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, CALL_SITE) != CALLEE:
        raise AssertionError("callee target mismatch")
    r13_value = SDA_WORD - sda_offset(dol, SDA_SITE)
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook_callee(cpu, address, size, data):
        if address == CALLEE:
            state["events"].append(cpu.reg_read(UC_PPC_REG_0 + 3))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook_callee)

    rng = random.Random(0x16DC)
    flags = [0, 1, 0xFFFFFFFF, rng.getrandbits(32)]
    arguments = [0, OBJECT]
    cases = []
    for flag in flags:
        for argument in arguments:
            for _ in range(32):
                cases.append((flag, argument, bytes(rng.getrandbits(8) for _ in range(0x20))))

    for flag, argument, object_bytes in cases:
        state["events"] = []
        setup(original, r13_value, flag, argument, object_bytes)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": [flag, argument], "reason": "original did not return"})
        expected = (original.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                    bytes(original.cpu.mem_read(OBJECT, 0x20)))

        state["events"] = []
        setup(candidate, r13_value, flag, argument, object_bytes)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = (candidate.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                  bytes(candidate.cpu.mem_read(OBJECT, 0x20)))
        if actual != expected:
            raise AssertionError({"case": [flag, argument], "expected": [expected[0], expected[1]],
                                  "actual": [actual[0], actual[1]]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)},
        "dol_sha1": dol.sha1, "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C16DC: the small-data flag at 0x80259730 (aligned through r13), the null and non-null argument paths, the callee func_800C03A8 call with 0x800F9320 (intercepted; argument compared), the returned word at argument+8, and the object block compared in full.",
        "dependencies": [{"name": "func_800C03A8", "address": hex(CALLEE),
            "treatment": "decoded from the DOL bl at 0x800C170C; intercepted at the call boundary; argument compared; return value discarded by the caller"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c16dc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C16DC whole-routine comparisons")


if __name__ == "__main__":
    main()
