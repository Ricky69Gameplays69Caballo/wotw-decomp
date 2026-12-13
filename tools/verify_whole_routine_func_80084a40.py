"""Differentially verify the whole original routines func_80084A40 and func_80083450 (buffered writers) against the pristine DOL.

Both call func_800C7868 (0x800C7868, intercepted at each bl site: decoded and asserted; arguments recorded; returns a scripted value that is
0 about one time in four). r13 is set to the DOL's small-data base (0x802613A0, derived from the 0x8110 offsets). Random buffer contents, count
(0..0x7F, cursor = buffer + count), data bytes, lengths (0..300) and modes (1 and others). Return values, recorded calls, count, cursor and the
buffer bytes are compared.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6,
    UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

FLUSH = 0x800C7868
SDA = 0x802613A0
DATA = 0x80400000
ROUTINES = {
    "func_80084A40": dict(start=0x80084A40, buffer=0x801ED544, count=0x802594B0, cursor=0x802594B4, sites=[0x80084A70, 0x80084ADC]),
    "func_80083450": dict(start=0x80083450, buffer=0x801ED4C4, count=0x802594A8, cursor=0x802594AC, sites=[0x80083480, 0x800834EC]),
}
REPORT = ROOT / "build/research/whole-routine-func-80084a40-verification.json"
REPORT2 = ROOT / "build/research/whole-routine-func-80083450-verification.json"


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
    for report in (REPORT, REPORT2):
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    for info in ROUTINES.values():
        for site in info["sites"]:
            if branch_target(dol, site) != FLUSH:
                raise AssertionError({"call target": hex(site)})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {name: (info["start"], "gpr") for name, info in ROUTINES.items()})
    candidate = PowerPCMachine(dol, {name: (0, None) for name in ROUTINES}, elf=elf)
    state = {"events": [], "script": None}

    def hook(cpu, address, size, data):
        if address == FLUSH:
            args = tuple(cpu.reg_read(r) for r in (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5))
            snap = bytes(cpu.mem_read(args[1], 0x100))
            state["events"].append((args, snap))
            cpu.reg_write(UC_PPC_REG_3, state["script"].choice([0, 5, 9, 0x80]))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    counts = {}
    for name, info in ROUTINES.items():
        rng = random.Random(int(name[-5:], 16))
        cases = [rng.getrandbits(32) for _ in range(160)]

        def run(machine, start, seed):
            local = random.Random(seed)
            cpu = machine.cpu
            for i in range(32):
                cpu.reg_write(UC_PPC_REG_0 + i, 0)
            cpu.mem_write(info["buffer"], bytes(local.getrandbits(8) for _ in range(0x200)))
            length = local.choice([0, 1, 2, 5, 40, 127, 128, 129, 200, 300])
            cpu.mem_write(DATA, bytes(local.getrandbits(8) for _ in range(512)))
            count = local.randrange(0, 0x90)
            cpu.mem_write(info["count"], struct.pack(">I", count))
            cpu.mem_write(info["cursor"], struct.pack(">I", info["buffer"] + count))
            mode = local.choice([1, 0, 2, -1, 1])
            state["events"] = []
            state["script"] = random.Random(seed ^ 0x5A5A)
            cpu.reg_write(UC_PPC_REG_3, local.getrandbits(32))
            cpu.reg_write(UC_PPC_REG_4, DATA)
            cpu.reg_write(UC_PPC_REG_5, length)
            cpu.reg_write(UC_PPC_REG_6, mode & 0xFFFFFFFF)
            cpu.reg_write(UC_PPC_REG_13, SDA)
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.ctl_flush_tb()
            cpu.emu_start(start, STOP, count=500000)
            if cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"reason": "did not return"})
            return (cpu.reg_read(UC_PPC_REG_3), list(state["events"]), bytes(cpu.mem_read(info["buffer"], 0x200)),
                    bytes(cpu.mem_read(info["count"], 8)), bytes(cpu.mem_read(info["count"] & ~7, 16)))

        for index_case, seed in enumerate(cases):
            expected = run(original, info["start"], seed)
            actual = run(candidate, candidate.symbols[name], seed)
            if actual != expected:
                raise AssertionError({"routine": name, "case": index_case, "seed": seed, "expected": expected[:1] + expected[3:], "actual": actual[:1] + actual[3:]})
        counts[name] = len(cases)

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    for name, info in ROUTINES.items():
        report = {"status": "passed", "calls_compared": {name: counts[name]}, "dol_sha1": dol.sha1,
            "address": hex(info["start"]), "routes": ["return via LR"],
            "scope": f"Whole-routine differential check of {name} (buffered writer): 160 cases with random buffer, count, cursor, data, lengths and modes. func_800C7868 is intercepted at its bl sites (decoded and asserted), arguments and a buffer snapshot recorded, scripted return values. r13 = 0x802613A0. Return value, calls, count, cursor and buffer compared.",
            "dependencies": [{"name": "func_800C7868", "address": hex(FLUSH), "treatment": "intercepted at decoded bl sites; scripted return"}],
            "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                "research/whole_routine_candidates.cpp": sha(source),
                "research/whole_routine_candidates.ld": sha(linker_script),
                "tools/verify_whole_routine_func_80084a40.py": sha(Path(__file__))},
            "elf_path": "build/research/whole_routine_candidates.elf",
            "elf_sha256": sha(elf), "compile_commands": commands}
        (REPORT if name == "func_80084A40" else REPORT2).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {sum(counts.values())} pristine-DOL whole-routine comparisons (func_80084A40, func_80083450)")


if __name__ == "__main__":
    main()
