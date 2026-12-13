"""Differentially verify the whole original routine func_800BF39C (polling loop) against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BF39C"
START = 0x800BF39C
WORD_704, FLAG_B48 = 0x80259704, 0x80254B48
C0368, C27AC, BF340 = 0x800C0368, 0x800C27AC, 0x800BF340
CALL_SITES = {0x800BF3F4: C0368, 0x800BF3E4: C27AC, 0x800BF3F0: BF340}
SDA_SITE = 0x800BF3B0
REPORT = ROOT / "build/research/whole-routine-func-800bf39c-verification.json"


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
    for site, target in CALL_SITES.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target mismatch": hex(site)})
    word = struct.unpack(">I", dol.read(SDA_SITE, 4))[0]
    offset = (word & 0xFFFF) - 0x10000 if (word & 0x8000) else (word & 0xFFFF)
    r13_value = WORD_704 - offset

    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "script": []}

    def hook(cpu, address, size, data):
        if address == C27AC:
            value = state["script"].pop(0) if state["script"] else 0
            state["events"].append(("c27ac", value))
            cpu.reg_write(UC_PPC_REG_0 + 3, value & 0xFFFFFFFF)
        elif address == C0368:
            state["events"].append(("c0368",))
            word704 = struct.unpack(">I", bytes(cpu.mem_read(WORD_704, 4)))[0]
            if word704 != 0:
                cpu.mem_write(WORD_704, struct.pack(">I", word704 - 1))
        elif address == BF340:
            state["events"].append(("bf340",))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    def setup(machine, argument, word704, flag, script):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(WORD_704, struct.pack(">I", word704))
        cpu.mem_write(FLAG_B48, struct.pack(">I", flag))
        cpu.reg_write(UC_PPC_REG_13, r13_value)
        cpu.reg_write(UC_PPC_REG_3, argument)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["script"] = list(script)

    rng = random.Random(0xBF39C)
    cases = []
    for argument in (0, 1, 0xFFFFFFFF):
        for word704 in (0, 1, 2, 4, 7):
            for flag in (0, 1):
                for _ in range(4):
                    script = [rng.choice((0, 1, 0xFFFFFFFF)) for _ in range(12)]
                    cases.append((argument, word704, flag, script))

    for argument, word704, flag, script in cases:
        state["events"] = []
        setup(original, argument, word704, flag, script)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=200000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": [argument, word704, flag], "reason": "original did not return"})
        expected = (original.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                    struct.unpack(">I", bytes(original.cpu.mem_read(WORD_704, 4)))[0])

        state["events"] = []
        setup(candidate, argument, word704, flag, script)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=200000)
        actual = (candidate.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                  struct.unpack(">I", bytes(candidate.cpu.mem_read(WORD_704, 4)))[0])
        if actual != expected:
            raise AssertionError({"case": [argument, word704, flag], "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BF39C: the zero-argument result, and the polling loop over the small-data word at 0x80259704 (aligned through r13), with the flag at 0x80254B48, func_800C27AC (intercepted; scripted return), func_800BF340 (intercepted; event compared), and func_800C0368 (intercepted; decrements the word to end the loop). The return value, the ordered event sequence, and the final word are compared.",
        "dependencies": [
            {"name": "func_800C0368", "address": hex(C0368), "treatment": "decoded from the DOL bl at 0x800BF3F4; intercepted; decrements the word (verifier model)"},
            {"name": "func_800C27AC", "address": hex(C27AC), "treatment": "decoded from the DOL bl at 0x800BF3E4; intercepted; scripted return value"},
            {"name": "func_800BF340", "address": hex(BF340), "treatment": "decoded from the DOL bl at 0x800BF3F0; intercepted; event compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bf39c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BF39C whole-routine comparisons")


if __name__ == "__main__":
    main()
