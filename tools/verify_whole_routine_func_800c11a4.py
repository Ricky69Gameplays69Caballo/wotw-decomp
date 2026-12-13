"""Differentially verify the whole original routine func_800C11A4 (file activation) against the pristine DOL.

func_800C03A8 (variadic print, 0x800C03A8; decoded bl sites 0x800C11D0 and 0x800C121C) and func_800C1734 (0x800C1734; site 0x800C11EC) are
intercepted; their arguments are recorded in order (the print call's format pointer only; the routine passes no variadic arguments). The
words at 0x80259730 and 0x80204970 are zero about a third of the time. Calls and all words the routine can touch are compared.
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

NAME = "func_800C11A4"
START = 0x800C11A4
PRINT, STEP = 0x800C03A8, 0x800C1734
SITES = {0x800C11D0: PRINT, 0x800C11EC: STEP, 0x800C121C: PRINT}
FILE = 0x80400000
STATE = 0x80204970
GATE = 0x80259730
WORDS = [GATE, 0x80259760, 0x80259758, 0x80204994] + [STATE + o for o in (0, 0xA4, 0xAC, 0xCC)] + [FILE + 0xC, FILE + 8, FILE + 0x10]
REPORT = ROOT / "build/research/whole-routine-func-800c11a4-verification.json"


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
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address in (PRINT, STEP):
            state["events"].append(("print" if address == PRINT else "step", cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xC11A4)
    cases = [rng.getrandbits(32) for _ in range(128)]

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        for word in WORDS:
            cpu.mem_write(word, struct.pack(">I", 0 if local.random() < 0.34 and word in (GATE, STATE) else local.getrandbits(32) | 1))
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_3, FILE)
        cpu.reg_write(UC_PPC_REG_13, 0x802613A0)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return list(state["events"]), tuple(bytes(cpu.mem_read(word, 4)) for word in WORDS)

    for index_case, seed in enumerate(cases):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C11A4: 128 cases with random state words (gate and state words zero about a third of the time). The variadic print routine func_800C03A8 and func_800C1734 are intercepted at decoded bl sites with their first argument recorded. r13 is the small-data base 0x802613A0. Calls and every touched word are compared; the print routine is called with no variadic arguments.",
        "dependencies": [{"name": "func_800C03A8", "address": hex(PRINT), "treatment": "intercepted; format pointer recorded"},
            {"name": "func_800C1734", "address": hex(STEP), "treatment": "intercepted; argument recorded"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c11a4.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C11A4 whole-routine comparisons")


if __name__ == "__main__":
    main()
