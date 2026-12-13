"""Differentially verify the whole original routine InitCallback (DSP mailbox handshake over __CARDBlock) against the
pristine DOL.

DSPSendMailToDSP and DSPCheckMailToDSP are intercepted at their call boundaries. DSPCheck returns scripted values: a
finite list of nonzero values followed by zeros, identical for both executions. The send arguments and check counts are
recorded in order; the __CARDBlock region (0x801FF950 onward) is compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "InitCallback"
START = 0x800A3528
SEND_CALLS, CHECK_CALLS = (0x800A3560, 0x800A3574), (0x800A3564, 0x800A3578)
SEND, CHECK = 0x800D09B8, 0x800D0980
BLOCK = 0x801EF950
REGION = 0x200
REPORT = ROOT / "build/research/whole-routine-initcallback-verification.json"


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
    for site in SEND_CALLS:
        if branch_target(dol, site) != SEND:
            raise AssertionError({"send target": hex(branch_target(dol, site))})
    for site in CHECK_CALLS:
        if branch_target(dol, site) != CHECK:
            raise AssertionError({"check target": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "script": []}

    def hook(cpu, address, size, data):
        if address == SEND:
            state["events"].append(("send", cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        elif address == CHECK:
            value = state["script"].pop(0) if state["script"] else 0
            state["events"].append(("check", value))
            cpu.reg_write(UC_PPC_REG_0 + 3, value)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x1CB)
    cases = []
    for _ in range(96):
        argument = rng.choice([0x801EF980, 0x801EF980, rng.getrandbits(32), 0x801EF900, 0x801EFA00])
        script = [rng.choice([1, 0xFF]) for _ in range(rng.randrange(0, 4))]
        seed = rng.getrandbits(32)
        cases.append((argument, script, seed))

    def run(machine, start, argument, script, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(BLOCK, bytes(local.getrandbits(8) for _ in range(REGION)))
        cpu.reg_write(UC_PPC_REG_3, argument)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        state["script"] = list(script)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(BLOCK, REGION)))

    for index, (argument, script, seed) in enumerate(cases):
        expected = run(original, START, argument, script, seed)
        actual = run(candidate, candidate.symbols[NAME], argument, script, seed)
        if actual != expected:
            raise AssertionError({"case": index, "argument": hex(argument), "expected": expected[0],
                "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of InitCallback: DSPSendMailToDSP (0x800D09B8) and DSPCheckMailToDSP (0x800D0980) are intercepted; sends are recorded with their word and the check results are scripted (finite nonzero list, then zero), so the polling loops terminate identically. The argument selects one of two sub-blocks of __CARDBlock; the 512-byte block region is compared in full. DSP hardware effects are not modeled.",
        "dependencies": [
            {"name": "DSPSendMailToDSP", "address": hex(SEND), "treatment": "decoded from the DOL bl at 0x800A3560 (and 0x800A3574); intercepted; word argument compared"},
            {"name": "DSPCheckMailToDSP", "address": hex(CHECK), "treatment": "decoded from the DOL bl at 0x800A3564 (and 0x800A3578); intercepted; scripted result"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_initcallback.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL InitCallback whole-routine comparisons")


if __name__ == "__main__":
    main()
