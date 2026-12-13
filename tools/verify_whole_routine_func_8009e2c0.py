"""Differentially verify the whole original routine func_8009E2C0 (CARD initialization) against the pristine DOL.

Eight callees (func_800C9F28 0x800C9F28, OSRegisterVersion 0x80088F94, DSPInit 0x800D09CC, fun_80088FC0, OSInitThreadQueue 0x8008CFE8,
OSCreateAlarm 0x80089018, func_8009E374 and OSRegisterResetFunction 0x8008BBBC) are intercepted at decoded bl sites; the first argument (only for the five callees that take one) is
recorded in order. func_800C9F28 returns a random value (stored as a halfword). r13 is the small-data base 0x802613A0. The two block words
that gate the routine are zero about a third of the time. Calls, the 0x220 block bytes and the stored halfword are compared.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8009E2C0"
START = 0x8009E2C0
SITES = {0x8009E2F8: 0x800C9F28, 0x8009E304: 0x80088F94, 0x8009E308: 0x800D09CC, 0x8009E30C: 0x80088FC0, 0x8009E320: 0x8008CFE8,
    0x8009E328: 0x80089018, 0x8009E340: 0x8009E374, 0x8009E34C: 0x8008BBBC}
BLOCKS = 0x801EF950
WITH_ARGUMENT = {0x80088F94, 0x8008CFE8, 0x80089018, 0x8009E374, 0x8008BBBC}
HALF = 0x80259CD8
VERSION = 0x80259628
REPORT = ROOT / "build/research/whole-routine-func-8009e2c0-verification.json"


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
    targets = set(SITES.values())
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "value": 0}

    def hook(cpu, address, size, data):
        if address in targets:
            state["events"].append((address, cpu.reg_read(UC_PPC_REG_3) if address in WITH_ARGUMENT else None))
            if address == 0x800C9F28:
                cpu.reg_write(UC_PPC_REG_3, state["value"])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x9E2C0)
    cases = [rng.getrandbits(32) for _ in range(128)]

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(BLOCKS, bytes(local.getrandbits(8) for _ in range(0x220)))
        for offset in (0x10C, 0x21C):
            if local.random() < 0.34:
                cpu.mem_write(BLOCKS + offset, bytes(4))
        cpu.mem_write(HALF, bytes(local.getrandbits(8) for _ in range(4)))
        cpu.mem_write(VERSION, struct.pack(">I", local.getrandbits(32)))
        state["events"] = []
        state["value"] = local.getrandbits(32)
        cpu.reg_write(UC_PPC_REG_13, 0x802613A0)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return list(state["events"]), bytes(cpu.mem_read(BLOCKS, 0x220)), bytes(cpu.mem_read(HALF, 4))

    for index_case, seed in enumerate(cases):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8009E2C0: 128 cases with random block bytes (the two gating words zero about a third of the time). Eight callees are intercepted at decoded bl sites with their first argument recorded in order; func_800C9F28 returns a random value. r13 = 0x802613A0. Calls, the 0x220 block bytes and the stored halfword are compared.",
        "dependencies": [{"name": hex(a), "address": hex(a), "treatment": "intercepted at decoded bl site"} for a in sorted(targets)],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8009e2c0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8009E2C0 whole-routine comparisons")


if __name__ == "__main__":
    main()
