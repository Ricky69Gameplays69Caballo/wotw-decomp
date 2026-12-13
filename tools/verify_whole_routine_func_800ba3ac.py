"""Differentially verify the whole original routine func_800BA3AC (GX TEV and alpha state setup) against the pristine DOL.

Eight GX routines are intercepted at their call boundaries and their arguments recorded in order: GXSetTevColorOp (0x800A849C),
GXSetTevColorIn (0x800A8414), GXSetTevAlphaOp (0x800A8504), GXSetTevAlphaIn (0x800A8458), GXSetAlphaCompare (0x800A87DC), GXSetTevColor
(0x800A856C, whose color is passed by stack address: the interception records the copied word's contents), GXSetZMode (0x800AA6D8) and
GXSetCullMode (0x800A5F94). Each bl site is decoded from the DOL and asserted. The word at 0x80188968 is randomized per case. The
recorded calls are compared in full; the routine writes no memory of its own.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_8, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BA3AC"
START = 0x800BA3AC
TEV_COLOR_OP, TEV_COLOR_IN, TEV_ALPHA_OP, TEV_ALPHA_IN = 0x800A849C, 0x800A8414, 0x800A8504, 0x800A8458
ALPHA_COMPARE, TEV_COLOR, Z_MODE, CULL_MODE = 0x800A87DC, 0x800A856C, 0x800AA6D8, 0x800A5F94
CALLS = {0x800BA3D0: TEV_COLOR_OP, 0x800BA3E8: TEV_COLOR_IN, 0x800BA404: TEV_ALPHA_OP, 0x800BA41C: TEV_ALPHA_IN,
    0x800BA434: ALPHA_COMPARE, 0x800BA44C: TEV_COLOR, 0x800BA45C: Z_MODE, 0x800BA464: CULL_MODE}
COLOR_WORD = 0x80188968
REPORT = ROOT / "build/research/whole-routine-func-800ba3ac-verification.json"
NAMES = {TEV_COLOR_OP: "tev_color_op", TEV_COLOR_IN: "tev_color_in", TEV_ALPHA_OP: "tev_alpha_op",
    TEV_ALPHA_IN: "tev_alpha_in", ALPHA_COMPARE: "alpha_compare", TEV_COLOR: "tev_color", Z_MODE: "z_mode",
    CULL_MODE: "cull_mode"}
ARGUMENT_COUNTS = {TEV_COLOR_OP: 6, TEV_COLOR_IN: 5, TEV_ALPHA_OP: 6, TEV_ALPHA_IN: 5, ALPHA_COMPARE: 5,
    TEV_COLOR: 2, Z_MODE: 3, CULL_MODE: 1}
ARGUMENT_REGISTERS = [UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_8]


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


def in_stack(address):
    return STACK - 0x2000 <= address <= STACK + 0x2000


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

    def hook(cpu, address, size, data):
        if address not in NAMES:
            return
        count = ARGUMENT_COUNTS[address]
        arguments = [cpu.reg_read(r) for r in ARGUMENT_REGISTERS[:count]]
        if address == TEV_COLOR:
            pointer = arguments[1]
            arguments[1] = bytes(cpu.mem_read(pointer, 4)) if in_stack(pointer) else ("raw", pointer)
        state["events"].append((NAMES[address], *arguments))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x800BA3AC)
    cases = [rng.getrandbits(32) for _ in range(96)]

    def run(machine, start, word, seed):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        cpu.mem_write(COLOR_WORD, word.to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return list(state["events"])

    for index_case, word in enumerate(cases):
        expected = run(original, START, word, 0)
        actual = run(candidate, candidate.symbols[NAME], word, 0)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BA3AC: 96 cases with random color words at 0x80188968. Eight GX routines are intercepted with their arguments recorded in order (GXSetTevColor by the contents of its stack-copied color). Each bl site is decoded and asserted. The routine writes no memory of its own; the recorded calls are compared in full.",
        "dependencies": [
            {"name": "GXSetTevColorOp", "address": hex(TEV_COLOR_OP), "treatment": "SDK; decoded from DOL bl at 0x800BA3D0; intercepted; six arguments"},
            {"name": "GXSetTevColorIn", "address": hex(TEV_COLOR_IN), "treatment": "SDK; decoded from DOL bl at 0x800BA3E8; intercepted; five arguments"},
            {"name": "GXSetTevAlphaOp", "address": hex(TEV_ALPHA_OP), "treatment": "SDK; decoded from DOL bl at 0x800BA404; intercepted; six arguments"},
            {"name": "GXSetTevAlphaIn", "address": hex(TEV_ALPHA_IN), "treatment": "SDK; decoded from DOL bl at 0x800BA41C; intercepted; five arguments"},
            {"name": "GXSetAlphaCompare", "address": hex(ALPHA_COMPARE), "treatment": "SDK; decoded from DOL bl at 0x800BA434; intercepted; five arguments"},
            {"name": "GXSetTevColor", "address": hex(TEV_COLOR), "treatment": "SDK; decoded from DOL bl at 0x800BA44C; intercepted; color compared by stack-copy contents"},
            {"name": "GXSetZMode", "address": hex(Z_MODE), "treatment": "SDK; decoded from DOL bl at 0x800BA45C; intercepted; three arguments"},
            {"name": "GXSetCullMode", "address": hex(CULL_MODE), "treatment": "SDK; decoded from DOL bl at 0x800BA464; intercepted; one argument"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800ba3ac.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BA3AC whole-routine comparisons")


if __name__ == "__main__":
    main()
