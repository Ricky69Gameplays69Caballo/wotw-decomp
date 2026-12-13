"""Differentially verify the whole original routine func_800B635C (display setup) against the pristine DOL.

The routine calls eleven SDK functions. Each of the twelve call sites is decoded from the DOL and asserted. Every callee is intercepted
in both machines: its integer or float argument registers are recorded (floats from f1 to f6 as raw 64-bit values), and it returns
through LR. GXGetYScaleFactor and GXSetDispCopyYScale return scripted 32-bit values, which the routine uses. The record at
0x81600000 holds the width and height halfwords, the Y-scale halfword, the copy-filter byte and the pixel-format flag byte, and the
word at 0x801887B8 selects the default pixel format. The conversions from halfword to float use exact double arithmetic in the
original, so the candidate's direct conversion gives the same bits. The record and the globals 0x80188760, 0x801887B4 and 0x801887B8
are compared, with all recorded calls.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_FPR1, UC_PPC_REG_FPR2, UC_PPC_REG_FPR3, UC_PPC_REG_FPR4, UC_PPC_REG_FPR5, UC_PPC_REG_FPR6,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800B635C"
START = 0x800B635C
R13 = 0x802613A0
RECORD = 0x81600000
GLOBAL_RECORD, GLOBAL_FLAG, GLOBAL_FORMAT = 0x80188760, 0x801887B4, 0x801887B8
REGIONS = [(RECORD, 0x40), (GLOBAL_RECORD, 4), (GLOBAL_FLAG, 4), (GLOBAL_FORMAT, 4)]
# callee address, name, integer argument count, float argument count, returns a scripted value
CALLEES = {
    0x80097F60: ("VIConfigure", 1, 0, False),
    0x80098924: ("VISetBlack", 1, 0, False),
    0x80098788: ("VIFlush", 0, 0, False),
    0x800A8DB8: ("GXSetViewport", 0, 6, False),
    0x800A8E00: ("GXSetScissor", 4, 0, False),
    0x800A6308: ("GXGetYScaleFactor", 2, 0, True),
    0x800A6540: ("GXSetDispCopyYScale", 1, 0, True),
    0x800A6030: ("GXSetDispCopySrc", 4, 0, False),
    0x800A6128: ("GXSetDispCopyDst", 2, 0, False),
    0x800A6684: ("GXSetCopyFilter", 4, 0, False),
    0x800AA740: ("GXSetPixelFmt", 2, 0, False),
}
CALL_SITES = ((0x800B6378, 0x80097F60), (0x800B6380, 0x80098924), (0x800B6384, 0x80098788),
    (0x800B63E0, 0x800A8DB8), (0x800B63F4, 0x800A8E00), (0x800B6400, 0x800A6308), (0x800B6404, 0x800A6540),
    (0x800B641C, 0x800A6030), (0x800B6428, 0x800A6128), (0x800B643C, 0x800A6684), (0x800B6454, 0x800AA740),
    (0x800B6468, 0x800AA740))
FPRS = [UC_PPC_REG_FPR1, UC_PPC_REG_FPR2, UC_PPC_REG_FPR3, UC_PPC_REG_FPR4, UC_PPC_REG_FPR5, UC_PPC_REG_FPR6]
REPORT = ROOT / "build/research/whole-routine-func-800b635c-verification.json"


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
    for site, target in CALL_SITES:
        if branch_target(dol, site) != target:
            raise AssertionError({"call site": hex(site), "target": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"calls": [], "script": []}

    def hook(cpu, address, size, data):
        if address not in CALLEES:
            return
        _, int_count, float_count, returns = CALLEES[address]
        integers = tuple(cpu.reg_read(reg) for reg in (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6)[:int_count])
        floats = tuple(cpu.reg_read(reg) for reg in FPRS[:float_count])
        state["calls"].append((address, integers, floats))
        if returns:
            cpu.reg_write(UC_PPC_REG_3, state["script"].pop(0) & 0xFFFFFFFF)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x800B635C)

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["calls"] = []
        state["script"] = [local.getrandbits(32), local.getrandbits(32)]
        record = bytearray(local.getrandbits(8) for _ in range(0x40))
        record[4:6] = local.randrange(0, 0x1000).to_bytes(2, "big")
        record[6:8] = local.randrange(0, 0x1000).to_bytes(2, "big")
        record[8:10] = local.randrange(0, 0x1000).to_bytes(2, "big")
        record[0x19] = local.choice([0, 1, 2, 0x80, local.getrandbits(8)])
        cpu.mem_write(RECORD, bytes(record))
        cpu.mem_write(GLOBAL_RECORD, b"\x00\x00\x00\x00")
        cpu.mem_write(GLOBAL_FLAG, local.getrandbits(32).to_bytes(4, "big"))
        cpu.mem_write(GLOBAL_FORMAT, local.getrandbits(32).to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_3, RECORD)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        memory = [bytes(cpu.mem_read(address, length)) for address, length in REGIONS]
        return (list(state["calls"]), memory)

    seeds = [rng.getrandbits(32) for _ in range(96)]
    for index_case, seed in enumerate(seeds):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed,
                "expected_calls": [(hex(a), i, f) for a, i, f in expected[0]],
                "actual_calls": [(hex(a), i, f) for a, i, f in actual[0]]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    dependencies = [{"name": name, "address": hex(address), "treatment": "decoded from DOL bl; intercepted; argument registers recorded"
        + ("; scripted 32-bit return" if returns else "")}
        for address, (name, _, _, returns) in CALLEES.items()]
    report = {"status": "passed", "calls_compared": {NAME: len(seeds)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B635C: 96 fixtures with random width, height and Y-scale halfwords, random copy-filter and format bytes, and random globals. Eleven SDK callees are decoded at twelve call sites, intercepted in both machines, and their integer and float arguments are compared. GXGetYScaleFactor and GXSetDispCopyYScale return scripted values. The record and the globals 0x80188760, 0x801887B4 and 0x801887B8 are compared in full.",
        "dependencies": dependencies,
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b635c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(seeds)} pristine-DOL func_800B635C whole-routine comparisons")


if __name__ == "__main__":
    main()
