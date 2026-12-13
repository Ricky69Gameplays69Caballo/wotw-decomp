"""Differentially verify the whole original routine func_800C9F28 (state halfword from an MMIO flag) against the
pristine DOL.

The routine has no calls. The state halfword is read through r13 (set to the small-data base for 0x80259880). The
hardware page at 0xCC000000 is mapped as ordinary memory; the MMIO halfword at 0xCC00206E is compared as memory only,
and its hardware behavior is not modeled. The return value and the state, the 0x800000CC word and the MMIO halfword
are compared for every combination of state, word and MMIO value in the chosen sets, plus random cases.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C9F28"
START = 0x800C9F28
STATE = 0x80259880
R13 = 0x802613A0   # lhz/sth 0x84E0(r13) reach 0x80259880 (displacement -0x7B20)
WORD = 0x800000CC
MMIO = 0xCC00206E
HW_BASE, HW_SIZE = 0xCC000000, 0x10000
REPORT = ROOT / "build/research/whole-routine-func-800c9f28-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    for machine in (original, candidate):
        machine.cpu.mem_map(HW_BASE, HW_SIZE)

    rng = random.Random(0x9F28)
    states = [0, 1, 2, 3, 0xFFFF, 0x8000, rng.getrandbits(16)]
    words = [0, 1, 0xFFFFFFFF, 0x80000000, rng.getrandbits(32)]
    mmios = [0, 0x2, 0x1, 0x3, 0xFFFD, 0xFFFF, rng.getrandbits(16)]
    cases = [(s, w, m) for s in states for w in words for m in mmios]
    cases += [(rng.getrandbits(16), rng.getrandbits(32), rng.getrandbits(16)) for _ in range(64)]

    def run(machine, start, state, word, mmio):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(STATE, struct.pack(">H", state))
        cpu.mem_write(WORD, struct.pack(">I", word))
        cpu.mem_write(MMIO, struct.pack(">H", mmio))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3), bytes(cpu.mem_read(STATE, 2)), bytes(cpu.mem_read(WORD, 4)),
                bytes(cpu.mem_read(MMIO, 2)))

    for index, (state, word, mmio) in enumerate(cases):
        expected = run(original, START, state, word, mmio)
        actual = run(candidate, candidate.symbols[NAME], state, word, mmio)
        if actual != expected:
            raise AssertionError({"case": index, "state": hex(state), "word": hex(word), "mmio": hex(mmio),
                "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C9F28 (no calls): state halfword values 0 to 0xFFFF through r13 and the 0x800000CC word and MMIO halfword 0xCC00206E over directed and random combinations. The return value, the state halfword, the word and the MMIO halfword are compared. MMIO hardware behavior is not modeled; the page is mapped as ordinary memory.",
        "dependencies": [
            {"name": "hardware page 0xCC000000", "address": hex(HW_BASE), "treatment": "mapped as ordinary memory in both executions; MMIO effects not modeled"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c9f28.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C9F28 whole-routine comparisons")


if __name__ == "__main__":
    main()
