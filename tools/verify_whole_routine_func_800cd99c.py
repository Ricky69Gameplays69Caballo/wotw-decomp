"""Differentially verify the whole original routine func_800CD99C against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_FPR1,
    UC_PPC_REG_FPR2, UC_PPC_REG_FPR3, UC_PPC_REG_FPR4, UC_PPC_REG_FPR5, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800CD99C"
START = 0x800CD99C
CALLEE_CALL, CALLEE = 0x800CD9DC, 0x800CD048
DISABLE, RESTORE = 0x8008B060, 0x8008B088
OBJECT = 0x81350000
REPORT = ROOT / "build/research/whole-routine-func-800cd99c-verification.json"
FPRS = (UC_PPC_REG_FPR1, UC_PPC_REG_FPR2, UC_PPC_REG_FPR3, UC_PPC_REG_FPR4, UC_PPC_REG_FPR5)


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


def fpr_to_float_bits(fpr):
    value = struct.unpack(">d", struct.pack(">Q", fpr))[0]
    return struct.unpack(">I", struct.pack(">f", value))[0]


def float_bits_to_fpr(bits):
    value = struct.unpack(">f", struct.pack(">I", bits & 0xFFFFFFFF))[0]
    return struct.unpack(">Q", struct.pack(">d", value))[0]


def setup(machine, object_bytes, previous_unused=None):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(OBJECT, object_bytes)
    cpu.reg_write(UC_PPC_REG_3, OBJECT)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, CALLEE_CALL) != CALLEE:
        raise AssertionError("func_800CD048 call target mismatch")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "result": 0, "previous": 0}

    def hook(cpu, address, size, data):
        if address == DISABLE:
            cpu.reg_write(UC_PPC_REG_0 + 3, state["previous"] & 0xFFFFFFFF)
            state["events"].append(("disable",))
        elif address == RESTORE:
            state["events"].append(("restore", cpu.reg_read(UC_PPC_REG_0 + 3)))
        elif address == CALLEE:
            floats = tuple(fpr_to_float_bits(cpu.reg_read(r)) for r in FPRS)
            state["events"].append(("callee", cpu.reg_read(UC_PPC_REG_0 + 3), floats))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["result"] & 0xFFFFFFFF)
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xD99C)
    results = [0, 1, 0xFFFFFFFF, rng.getrandbits(32)]
    previous_values = [0, 1, 0x80000000]
    cases = []
    for result in results:
        for previous in previous_values:
            for _ in range(16):
                cases.append((result, previous, bytes(rng.getrandbits(8) for _ in range(0x200))))
    cases += [(rng.getrandbits(32), rng.getrandbits(32), bytes(rng.getrandbits(8) for _ in range(0x200)))
              for _ in range(256)]

    for result, previous, object_bytes in cases:
        state["result"] = result
        state["previous"] = previous
        state["events"] = []
        setup(original, object_bytes)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "original did not return"})
        expected = (original.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                    bytes(original.cpu.mem_read(OBJECT, 0x200)))

        state["events"] = []
        setup(candidate, object_bytes)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = (candidate.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                  bytes(candidate.cpu.mem_read(OBJECT, 0x200)))
        if actual != expected:
            raise AssertionError({"expected": [expected[0], expected[1]], "actual": [actual[0], actual[1]],
                                  "object_equal": actual[2] == expected[2]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800CD99C: interrupts are intercepted; the object byte at +0x13C is cleared; the five floats (+0x140, +0x148, +0x144, +0x14C, +0x150 in f1..f5) and the object pointer are passed to func_800CD048, which is intercepted with its arguments and floats recorded and compared; the callee's result is returned in r3; the full 0x200-byte object block is compared.",
        "dependencies": [
            {"name": "func_800CD048", "address": hex(CALLEE),
             "treatment": "decoded from the DOL bl at 0x800CD9DC; intercepted; object pointer and f1..f5 compared; controlled return value"},
            {"name": "OSDisableInterrupts", "address": hex(DISABLE), "treatment": "intercepted; deterministic return value"},
            {"name": "OSRestoreInterrupts", "address": hex(RESTORE), "treatment": "intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800cd99c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800CD99C whole-routine comparisons")


if __name__ == "__main__":
    main()
