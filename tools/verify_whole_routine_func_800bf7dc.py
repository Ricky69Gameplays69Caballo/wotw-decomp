"""Differentially verify the whole original routine func_800BF7DC against the pristine DOL.

Its four callees (0x800BC4C4, 0x800C10B0, 0x800C10D0 and func_800BF340) are intercepted at their call boundaries;
their ordered calls and arguments are compared. The state block at 0x80254840 is randomized and compared in full.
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

NAME = "func_800BF7DC"
START = 0x800BF7DC
CALLS = {0x800BF810: 0x800C10B0, 0x800BF820: 0x800C10D0, 0x800BF838: 0x800BF4C4, 0x800BF83C: 0x800BF340}
BLOCK, BLOCK_SIZE = 0x80254840, 0x400
REPORT = ROOT / "build/research/whole-routine-func-800bf7dc-verification.json"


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
    state = {"events": []}
    intercepted = {0x800C10B0: "c10b0", 0x800C10D0: "c10d0", 0x800BF4C4: "bf4c4", 0x800BF340: "bf340"}

    def hook(cpu, address, size, data):
        if address not in intercepted:
            return
        if address == 0x800BF340:
            state["events"].append(("bf340",))
        elif address == 0x800BF4C4:
            state["events"].append(("bf4c4", cpu.reg_read(UC_PPC_REG_3)))
        else:
            state["events"].append((intercepted[address], cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xBF7DC)
    cases = []
    for _ in range(96):
        argument = rng.choice([0, 0, rng.getrandbits(32), 1])
        seed = rng.getrandbits(32)
        cases.append((argument, seed))

    def run(machine, start, argument, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        block = bytearray(local.getrandbits(8) for _ in range(BLOCK_SIZE))
        struct.pack_into(">I", block, 0x300, local.choice([0, 0, 1, local.getrandbits(32)]))
        struct.pack_into(">I", block, 0x324, local.getrandbits(32))
        cpu.mem_write(BLOCK, bytes(block))
        cpu.reg_write(UC_PPC_REG_3, argument)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(BLOCK, BLOCK_SIZE)))

    for index, (argument, seed) in enumerate(cases):
        expected = run(original, START, argument, seed)
        actual = run(candidate, candidate.symbols[NAME], argument, seed)
        if actual != expected:
            raise AssertionError({"case": index, "argument": argument, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BF7DC: the zero and nonzero argument branches, the 0x300 gate choosing between 0x800C10B0 and 0x800C10D0, the flag store at 0x80254B48, and the final call to func_800BF340. All four callees are intercepted with ordered call and argument comparison; the 1 KiB state block is compared in full.",
        "dependencies": [
            {"name": "func_800BF4C4", "address": hex(0x800BF4C4), "treatment": "decoded from the DOL bl at 0x800BF838; intercepted; argument compared"},
            {"name": "0x800C10B0", "address": hex(0x800C10B0), "treatment": "decoded from the DOL bl at 0x800BF810; intercepted; arguments compared"},
            {"name": "0x800C10D0", "address": hex(0x800C10D0), "treatment": "decoded from the DOL bl at 0x800BF820; intercepted; arguments compared"},
            {"name": "func_800BF340", "address": hex(0x800BF340), "treatment": "decoded from the DOL bl at 0x800BF83C; intercepted; call compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bf7dc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BF7DC whole-routine comparisons")


if __name__ == "__main__":
    main()
