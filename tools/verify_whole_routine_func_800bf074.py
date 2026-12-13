"""Differentially verify the whole original routine func_800BF074 (object setup and per-entry callback loop) against the pristine DOL.

func_800BF4F8 (returns the object pointer, scripted here as a fixture object or null) and func_800C57C0 (called once per list
entry) are intercepted. Both bl sites are decoded from the DOL and asserted (0x800BF08C and 0x800BF0E8). Counts are 0 to 255:
the original's 8-bit loop index never terminates for counts of 256 or more, so those inputs are outside the verified set.
The recorded calls, the object block, and the argument record are compared in full. The routine's return value is not
compared: the original leaves whatever the last call returned in r3, which is not part of its behaviour.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BF074"
START = 0x800BF074
GET_OBJECT, ELEMENT = 0x800BF4F8, 0x800C57C0
CALLS = {0x800BF08C: GET_OBJECT, 0x800BF0E8: ELEMENT}
OBJECT, OBJECT_SIZE = 0x81130100, 0x200
LIST, LIST_SIZE = 0x81131000, 0x500
RECORD, RECORD_SIZE = 0x81131800, 0x10
REPORT = ROOT / "build/research/whole-routine-func-800bf074-verification.json"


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
    state = {"events": [], "object": 0}

    def hook(cpu, address, size, data):
        if address == GET_OBJECT:
            state["events"].append(("object",))
            cpu.reg_write(UC_PPC_REG_3, state["object"])
        elif address == ELEMENT:
            state["events"].append(("element", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                cpu.reg_read(UC_PPC_REG_5)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x800BF074)
    cases = []
    for _ in range(96):
        count = rng.choice([0, 1, 2, rng.randrange(0, 256), 255])
        object_present = rng.random() < 0.85
        argument2 = rng.getrandbits(32)
        cases.append((count, object_present, argument2, rng.getrandbits(32)))

    def run(machine, start, count, object_present, argument2, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["object"] = OBJECT if object_present else 0
        cpu.mem_write(OBJECT, bytes(local.getrandbits(8) for _ in range(OBJECT_SIZE)))
        cpu.mem_write(OBJECT + 0x18, LIST.to_bytes(4, "big"))
        cpu.mem_write(OBJECT + 0x6C, count.to_bytes(4, "big"))
        cpu.mem_write(LIST, bytes(local.getrandbits(8) for _ in range(LIST_SIZE)))
        cpu.mem_write(RECORD, bytes(local.getrandbits(8) for _ in range(RECORD_SIZE)))
        cpu.reg_write(UC_PPC_REG_3, local.getrandbits(32))
        cpu.reg_write(UC_PPC_REG_4, argument2)
        cpu.reg_write(UC_PPC_REG_5, RECORD)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=2000000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)),
            bytes(cpu.mem_read(RECORD, RECORD_SIZE)))

    for index_case, (count, object_present, argument2, seed) in enumerate(cases):
        expected = run(original, START, count, object_present, argument2, seed)
        actual = run(candidate, candidate.symbols[NAME], count, object_present, argument2, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "count": count, "object_present": object_present,
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BF074: 96 cases with counts 0 to 255 (the original's 8-bit index does not terminate for 256 or more, so those are outside the set), object present or null, and random argument records. func_800BF4F8 and func_800C57C0 are intercepted with ordered arguments compared. The recorded calls, the object block and the argument record are compared in full; the return register is not compared.",
        "dependencies": [
            {"name": "func_800BF4F8", "address": hex(GET_OBJECT), "treatment": "decoded from DOL bl at 0x800BF08C; intercepted; returns fixture object or null"},
            {"name": "func_800C57C0", "address": hex(ELEMENT), "treatment": "decoded from DOL bl at 0x800BF0E8; intercepted; three arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bf074.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BF074 whole-routine comparisons")


if __name__ == "__main__":
    main()
