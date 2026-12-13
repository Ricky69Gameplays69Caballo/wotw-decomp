"""Differentially verify the whole original routine func_8001FD74 (four-entry dispatch through a struct's indirect target) against the pristine DOL.

func_800066C8 (verified) and func_80010844 (verified) are intercepted at their bl sites (0x8001FDB0 and 0x8001FE40, decoded and asserted). The
indirect target at [object+0x1C]+0x5C is a fixture hook address (0x81180000); each indirect call is recorded (its two arguments) and returns
a scripted value: the first call returns a fixture block (0x81130000) in about half the cases, or zero; the second returns that same block. The
glob at 0x801A5B44 points to a block at 0x81150000 whose +0x4FC word is the first argument of func_800066C8. The object block at 0x81100000 is
random over the 0x6440 bytes the routine touches, with mode bytes -3 to 5. The recorded calls, the object block and the fixture block are compared
in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8001FD74"
START = 0x8001FD74
GET_VALUE, OUTPUT = 0x800066C8, 0x80010844
CALL_SITES = {0x8001FDB0: GET_VALUE, 0x8001FE40: OUTPUT}
GLOB_POINTER = 0x801A5B44
GLOB, GLOB_SIZE = 0x81150000, 0x500
OBJECT, OBJECT_SIZE = 0x81100000, 0x6440
STRUCT = 0x81120000
HOOK = 0x81180000
STORE_BLOCK = 0x81130000
REPORT = ROOT / "build/research/whole-routine-func-8001fd74-verification.json"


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
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "value_returns": [], "indirect_returns": []}

    def hook(cpu, address, size, data):
        if address == GET_VALUE:
            state["events"].append(("get", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
            value = state["value_returns"].pop(0) if state["value_returns"] else 0
            cpu.reg_write(UC_PPC_REG_3, value & 0xFFFFFFFF)
        elif address == OUTPUT:
            state["events"].append(("output", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == HOOK:
            state["events"].append(("indirect", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
            value = state["indirect_returns"].pop(0) if state["indirect_returns"] else 0
            cpu.reg_write(UC_PPC_REG_3, value & 0xFFFFFFFF)
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8001FD74)
    cases = []
    for _ in range(96):
        value_returns = [rng.choice([0, 0, 1, 7]) for _ in range(4)]
        first_return = STORE_BLOCK if rng.random() < 0.5 else 0
        target_offset = rng.choice([0x40, 0x80, 0x100, rng.randrange(-0x40, 0x200)])
        modes = [rng.randrange(-3, 6) & 0xFF for _ in range(4)]
        cases.append((value_returns, first_return, target_offset, modes, rng.getrandbits(32)))

    def run(machine, start, value_returns, first_return, target_offset, modes, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["value_returns"] = list(value_returns)
        state["indirect_returns"] = [first_return, STORE_BLOCK] if first_return else []
        cpu.mem_write(GLOB_POINTER, GLOB.to_bytes(4, "big"))
        glob = bytearray(local.getrandbits(8) for _ in range(GLOB_SIZE))
        glob[0x4FC:0x500] = local.getrandbits(32).to_bytes(4, "big")
        cpu.mem_write(GLOB, bytes(glob))
        cpu.mem_write(STRUCT, bytes(local.getrandbits(8) for _ in range(0x80)))
        cpu.mem_write(STRUCT + 0x58, (target_offset & 0xFFFF).to_bytes(2, "big"))
        cpu.mem_write(STRUCT + 0x5C, HOOK.to_bytes(4, "big"))
        cpu.mem_write(STORE_BLOCK, bytes(local.getrandbits(8) for _ in range(0x60)))
        obj = bytearray(local.getrandbits(8) for _ in range(OBJECT_SIZE))
        obj[0x1C:0x20] = STRUCT.to_bytes(4, "big")
        for index, mode in enumerate(modes):
            obj[0x2F28 + 0x90 * index] = mode
        cpu.mem_write(OBJECT, bytes(obj))
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=200000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)), bytes(cpu.mem_read(STORE_BLOCK, 0x60)),
            bytes(cpu.mem_read(GLOB, GLOB_SIZE)))

    indirect_counts = {"none": 0, "once": 0, "twice": 0}
    for index_case, (value_returns, first_return, target_offset, modes, seed) in enumerate(cases):
        args = (value_returns, first_return, target_offset, modes, seed)
        expected = run(original, START, *args)
        actual = run(candidate, candidate.symbols[NAME], *args)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected[0], "actual": actual[0]})
        indirect = sum(1 for event in expected[0] if event[0] == "indirect")
        indirect_counts["none" if indirect == 0 else ("once" if indirect == 1 else "twice")] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8001FD74: 96 cases with func_800066C8 scripted per entry (zero or nonzero), the indirect target at [object+0x1C]+0x5C set to a hook (its first argument offset from the struct's halfword at +0x58), the indirect returns scripted (a fixture block or zero, then the block again), and mode bytes -3 to 5. func_800066C8 and func_80010844 are intercepted at their decoded bl sites (0x8001FDB0 and 0x8001FE40); the indirect calls are recorded. The object block, the store block, the glob block and the recorded calls are compared in full. Indirect-call counts: " + json.dumps(indirect_counts) + ".",
        "dependencies": [
            {"name": "func_800066C8", "address": hex(GET_VALUE), "treatment": "verified; decoded from DOL bl at 0x8001FDB0; intercepted; scripted return"},
            {"name": "func_80010844", "address": hex(OUTPUT), "treatment": "verified; decoded from DOL bl at 0x8001FE40; intercepted; two arguments compared"},
            {"name": "indirect target ([object+0x1C]+0x5C)", "address": hex(HOOK), "treatment": "fixture hook address; intercepted; arguments recorded; scripted return"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8001fd74.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8001FD74 whole-routine comparisons; indirect calls {indirect_counts}")


if __name__ == "__main__":
    main()
