"""Differentially verify the whole original routines func_800AD25C and func_800ABDEC against the pristine DOL."""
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

OBJECT = 0x81350000
SLOT_WORD = 0x802596A8
SLOT_TARGET = 0x81360000  # the word at SLOT_WORD points here
REPORT = ROOT / "build/research/whole-routine-func-800ad25c-verification.json"

AD25C_CALLS = {0x800AD284: 0x800C6F38, 0x800AD290: 0x800AD198, 0x800AD2AC: 0x800AD234}
ABDEC_CALLS = {0x800ABE04: 0x8008B060, 0x800ABE18: 0x8008B4B0, 0x800ABE24: 0x8008B428, 0x800ABE38: 0x8008B088}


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
    value = word & 0xFFFF
    return value - 0x10000 if value & 0x8000 else value


def setup(machine, name, arg_a, arg_b, r13_value, arena_bytes):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(OBJECT, arena_bytes[:0x20])
    cpu.mem_write(SLOT_TARGET, arena_bytes[0x20:0x40])
    cpu.mem_write(SLOT_WORD, struct.pack(">I", SLOT_TARGET))
    cpu.reg_write(UC_PPC_REG_13, r13_value)
    cpu.reg_write(UC_PPC_REG_3, arg_a)
    cpu.reg_write(UC_PPC_REG_4, arg_b)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    for table in (AD25C_CALLS, ABDEC_CALLS):
        for site, target in table.items():
            if branch_target(dol, site) != target:
                raise AssertionError({"call target mismatch": hex(site)})
    # The slot load at 0x800ABE28 is "lwz r4, off(r13)"; align r13 so it reads SLOT_WORD.
    off = sda_offset(dol, 0x800ABE28)
    r13_value = SLOT_WORD - off

    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    originals = {"func_800AD25C": PowerPCMachine(dol, {"orig_ad25c": (0x800AD25C, "gpr")}),
                 "func_800ABDEC": PowerPCMachine(dol, {"orig_abdec": (0x800ABDEC, "gpr")})}
    candidate = PowerPCMachine(dol, {"func_800AD25C": (0, None), "func_800ABDEC": (0, None)}, elf=elf)
    state = {"events": [], "ret_pool": [], "ret_index": 0, "return": 0}
    targets = {**AD25C_CALLS, **ABDEC_CALLS}

    callee_addresses = set(targets.values())

    def hook(cpu, address, size, data):
        # Intercept at the callee entry: both the DOL and the candidate reach these addresses.
        if address not in callee_addresses:
            return
        # Record only the arguments each callee takes; other registers are not part of the contract.
        nargs = {0x8008B060: 0}.get(address, 1)
        regs = (cpu.reg_read(UC_PPC_REG_0 + 3), cpu.reg_read(UC_PPC_REG_0 + 4))[:nargs]
        state["events"].append((hex(address),) + tuple(regs))
        if address in (0x800C6F38, 0x800AD198):
            cpu.reg_write(UC_PPC_REG_0 + 3, state["return"] & 0xFFFFFFFF)
        elif address == 0x8008B060:
            # OSDisableInterrupts returns the previous interrupt state; fixed so both executions agree.
            cpu.reg_write(UC_PPC_REG_0 + 3, 0x00002000)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in list(originals.values()) + [candidate]:
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xAD25C)
    cases_ad = []
    for size in (0, 1, 0x7F, 0x80, 0x81, 0x200, 0xFFFFFFFF):
        for ret in (0x81340000, 0x81345000, rng.getrandbits(32) & 0xFFFFF000 | 0x81000000):
            cases_ad.append((size, ret, bytes(rng.getrandbits(8) for _ in range(0x40))))
    cases_abdec = []
    for value in (0, 1, 0x40, 0x80000000, 0xFFFFFFFF):
        for _ in range(8):
            cases_abdec.append((value, bytes(rng.getrandbits(8) for _ in range(0x40))))
    for _ in range(128):
        cases_abdec.append((rng.getrandbits(32), bytes(rng.getrandbits(8) for _ in range(0x40))))

    counts = {"func_800AD25C": 0, "func_800ABDEC": 0}

    for size, ret, arena_bytes in cases_ad:
        state["return"] = ret
        obj = bytes(arena_bytes)
        state["events"] = []
        setup(originals["func_800AD25C"], "func_800AD25C", OBJECT, size, r13_value, obj)
        originals["func_800AD25C"].cpu.ctl_flush_tb()
        originals["func_800AD25C"].cpu.emu_start(0x800AD25C, STOP, count=100000)
        if originals["func_800AD25C"].cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"routine": "func_800AD25C", "reason": "original did not return"})
        expected = (list(state["events"]), bytes(originals["func_800AD25C"].cpu.mem_read(OBJECT, 0x20)))

        state["events"] = []
        setup(candidate, "func_800AD25C", OBJECT, size, r13_value, obj)
        candidate.cpu.emu_start(candidate.symbols["func_800AD25C"], STOP, count=100000)
        actual = (list(state["events"]), bytes(candidate.cpu.mem_read(OBJECT, 0x20)))
        if actual != expected:
            raise AssertionError({"routine": "func_800AD25C", "size": hex(size), "expected": expected[0],
                                  "actual": actual[0], "object_equal": actual[1] == expected[1]})
        counts["func_800AD25C"] += 1

    for value, arena_bytes in cases_abdec:
        state["events"] = []
        setup(originals["func_800ABDEC"], "func_800ABDEC", value, 0, r13_value, arena_bytes)
        originals["func_800ABDEC"].cpu.ctl_flush_tb()
        originals["func_800ABDEC"].cpu.emu_start(0x800ABDEC, STOP, count=100000)
        if originals["func_800ABDEC"].cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"routine": "func_800ABDEC", "reason": "original did not return"})
        expected = (originals["func_800ABDEC"].cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                    bytes(originals["func_800ABDEC"].cpu.mem_read(SLOT_TARGET, 4)))

        state["events"] = []
        setup(candidate, "func_800ABDEC", value, 0, r13_value, arena_bytes)
        candidate.cpu.emu_start(candidate.symbols["func_800ABDEC"], STOP, count=100000)
        actual = (candidate.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                  bytes(candidate.cpu.mem_read(SLOT_TARGET, 4)))
        if actual != expected:
            raise AssertionError({"routine": "func_800ABDEC", "value": hex(value), "expected": expected[:2],
                                  "actual": actual[:2]})
        counts["func_800ABDEC"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": counts, "dol_sha1": dol.sha1,
        "address": {"func_800AD25C": "0x800ad25c", "func_800ABDEC": "0x800abdec"}, "routes": ["return via LR"],
        "scope": "Whole-routine differential checks. func_800AD25C: the size argument selects func_800AD198 or func_800C6F38 (intercepted; return controlled; arguments compared) or func_800AD234 (intercepted; argument compared); the object words are compared. func_800ABDEC: the interrupt primitives (intercepted) and the mask or unmask of 0x40, the pointer read through small-data word 0x802596A8 (aligned through r13), the swap of the slot value, and the returned previous value are compared.",
        "dependencies": [
            {"name": "func_800C6F38", "address": "0x800c6f38", "treatment": "decoded from the DOL bl at 0x800AD284; intercepted; argument compared; controlled return"},
            {"name": "func_800AD198", "address": "0x800ad198", "treatment": "decoded from the DOL bl at 0x800AD290; intercepted; argument compared; controlled return"},
            {"name": "func_800AD234", "address": "0x800ad234", "treatment": "decoded from the DOL bl at 0x800AD2AC; intercepted; argument compared"},
            {"name": "OSDisableInterrupts / OSRestoreInterrupts / __OSMaskInterrupts / __OSUnmaskInterrupts", "address": "0x8008b060, 0x8008b088, 0x8008b428, 0x8008b4b0", "treatment": "decoded from the DOL bl sites; intercepted; arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800ad25c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {sum(counts.values())} pristine-DOL whole-routine comparisons "
          f"(func_800AD25C {counts['func_800AD25C']}, func_800ABDEC {counts['func_800ABDEC']})")


if __name__ == "__main__":
    main()
