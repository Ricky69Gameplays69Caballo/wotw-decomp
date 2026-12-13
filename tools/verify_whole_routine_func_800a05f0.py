"""Differentially verify the whole original routine func_800A05F0 (CARD channel abort) against the pristine DOL.

OSDisableInterrupts (0x8008B060), func_8008F668 (0x8008F668), func_8008FA98 (0x8008FA98), OSCancelAlarm (0x800892E0) and OSRestoreInterrupts
(0x8008B088) are intercepted at their decoded bl sites; arguments are recorded in order. Channels 0..3 with random block words (first word
zero about half the time). The recorded calls and the block words (first 0x110 bytes) are compared. The routine returns nothing.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800A05F0"
START = 0x800A05F0
SITES = {0x800A0624: 0x8008B060, 0x800A0640: 0x8008F668, 0x800A0648: 0x8008FA98, 0x800A0650: 0x800892E0, 0x800A0668: 0x8008B088}
NAMES = {0x8008B060: "disable", 0x8008F668: "f668", 0x8008FA98: "fa98", 0x800892E0: "cancel_alarm", 0x8008B088: "restore"}
COUNTS = {"disable": 0, "f668": 2, "fa98": 1, "cancel_alarm": 1, "restore": 1}
BLOCKS = 0x801EF950
REPORT = ROOT / "build/research/whole-routine-func-800a05f0-verification.json"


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
    for site, target in SITES.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "token": 0}

    def hook(cpu, address, size, data):
        if address in NAMES:
            name = NAMES[address]
            args = tuple(cpu.reg_read(r) for r in (UC_PPC_REG_3, UC_PPC_REG_4)[:COUNTS[name]])
            state["events"].append((name, *args))
            if name == "disable":
                cpu.reg_write(UC_PPC_REG_3, state["token"])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xA05F0)
    cases = [(i % 4, rng.getrandbits(32)) for i in range(128)]

    def run(machine, start, channel, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(BLOCKS, bytes(local.getrandbits(8) for _ in range(0x440)))
        if local.random() < 0.5:
            cpu.mem_write(BLOCKS + channel * 0x110, bytes(4))
        state["events"] = []
        state["token"] = local.getrandbits(32)
        cpu.reg_write(UC_PPC_REG_3, channel)
        cpu.reg_write(UC_PPC_REG_4, local.getrandbits(32))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return list(state["events"]), bytes(cpu.mem_read(BLOCKS, 0x440))

    for index_case, (channel, seed) in enumerate(cases):
        expected = run(original, START, channel, seed)
        actual = run(candidate, candidate.symbols[NAME], channel, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "channel": channel, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800A05F0: 128 cases over channels 0..3 with random CARD block words. Five callees (OSDisableInterrupts, func_8008F668, func_8008FA98, OSCancelAlarm, OSRestoreInterrupts) are intercepted at decoded bl sites with arguments recorded. Calls and the whole block array are compared; the return value is not meaningful.",
        "dependencies": [{"name": n, "address": hex(a), "treatment": "intercepted at decoded bl site"} for a, n in NAMES.items()],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800a05f0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800A05F0 whole-routine comparisons")


if __name__ == "__main__":
    main()
