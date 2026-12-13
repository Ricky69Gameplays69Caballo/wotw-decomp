"""Differentially verify the whole original routine func_800BF1DC (conditional random setup) against the pristine DOL.

func_800C023C, rand, func_800BFD04, func_800BD464 and func_800BCF60 are intercepted at their call boundaries. Scripted
results: func_800C023C returns zero or one; rand returns a scripted word. The SDK memset runs from the DOL. The 0x400-byte
block and the ordered events are compared. Entry registers r3..r6 are zero in both runs; func_800C023C is recorded with
its r7 argument only, which is the contract the call site uses.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_7, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BF1DC"
START = 0x800BF1DC
CALLS = {0x800BF1F4: 0x800C023C, 0x800BF208: 0x800827AC, 0x800BF238: 0x800BFD04,
         0x800BF23C: 0x800BD464, 0x800BF240: 0x800BCF60, 0x800BF230: 0x80082874}
C023C, RAND, BFD04, BD464, BCF60 = 0x800C023C, 0x800827AC, 0x800BFD04, 0x800BD464, 0x800BCF60
BLOCK, BLOCK_SIZE = 0x80254C78, 0x400
REPORT = ROOT / "build/research/whole-routine-func-800bf1dc-verification.json"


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
    state = {"events": [], "status": [], "rand": []}
    hooked = {C023C, RAND, BFD04, BD464, BCF60}

    def hook(cpu, address, size, data):
        if address not in hooked:
            return
        if address == C023C:
            value = state["status"].pop(0) if state["status"] else 0
            state["events"].append(("c023c", cpu.reg_read(UC_PPC_REG_7), value))
            cpu.reg_write(UC_PPC_REG_0 + 3, value)
        elif address == RAND:
            value = state["rand"].pop(0) if state["rand"] else 0x12345678
            state["events"].append(("rand", value))
            cpu.reg_write(UC_PPC_REG_0 + 3, value)
        elif address == BFD04:
            state["events"].append(("bfd04", cpu.reg_read(UC_PPC_REG_3)))
        elif address == BD464:
            state["events"].append(("bd464",))
        elif address == BCF60:
            state["events"].append(("bcf60",))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xBF1DC)
    cases = []
    for _ in range(96):
        status = rng.choice([0, 1, 1, rng.getrandbits(32)])
        rands = [rng.getrandbits(32)]
        seed = rng.getrandbits(32)
        cases.append((status, rands, seed))

    def run(machine, start, status, rands, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(BLOCK, bytes(local.getrandbits(8) for _ in range(BLOCK_SIZE)))
        state["status"] = [status]
        state["rand"] = list(rands)
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3), list(state["events"]), bytes(cpu.mem_read(BLOCK, BLOCK_SIZE)))

    for index, (status, rands, seed) in enumerate(cases):
        expected = run(original, START, status, rands, seed)
        actual = run(candidate, candidate.symbols[NAME], status, rands, seed)
        if actual != expected:
            raise AssertionError({"case": index, "status": hex(status), "expected": expected[1],
                "actual": actual[1]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BF1DC: func_800C023C (called with r7 = 0x800BF9A8; entry r3..r6 zero in both runs) returns zero or one; rand (0x800823AC) returns a random word forced odd when used; the SDK memset (0x80082874) runs from the DOL; func_800BFD04, func_800BD464 and func_800BCF60 are intercepted. Return value, ordered events, arguments and the 0x400-byte block are compared.",
        "dependencies": [
            {"name": "func_800C023C", "address": hex(C023C), "treatment": "decoded from the DOL bl at 0x800BF1F4; intercepted; scripted return; r7 argument compared"},
            {"name": "rand", "address": hex(RAND), "treatment": "decoded from the DOL bl at 0x800BF208; intercepted; scripted value"},
            {"name": "memset", "address": hex(0x80082874), "treatment": "decoded from the DOL bl at 0x800BF230; executed from the DOL"},
            {"name": "func_800BFD04", "address": hex(BFD04), "treatment": "decoded from the DOL bl at 0x800BF238; intercepted; argument compared"},
            {"name": "func_800BD464", "address": hex(BD464), "treatment": "decoded from the DOL bl at 0x800BF23C; intercepted"},
            {"name": "func_800BCF60", "address": hex(BCF60), "treatment": "decoded from the DOL bl at 0x800BF240; intercepted"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bf1dc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BF1DC whole-routine comparisons")


if __name__ == "__main__":
    main()
