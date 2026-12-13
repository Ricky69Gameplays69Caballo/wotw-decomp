"""Differentially verify the whole original routines func_800C27AC and func_800BB988 against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

WORD_730, WORD_780 = 0x80259730, 0x80259780
FLAG_9BC0, WORD_81C4, MESSAGE = 0x80189BC0, 0x801F81C4, 0x800F85EC
CALLEE_03A8, CALLEE_CF18, OSREPORT, PPCHALT = 0x800C03A8, 0x800BCF18, 0x8008A9B4, 0x80088400
REPORT = ROOT / "build/research/whole-routine-func-800c27ac-verification.json"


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


def sda_offset(dol, address):
    word = struct.unpack(">I", dol.read(address, 4))[0]
    value = word & 0xFFFF
    return value - 0x10000 if value & 0x8000 else value


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    checks = {
        "03A8": (branch_target(dol, 0x800C27D4), CALLEE_03A8),
        "CF18": (branch_target(dol, 0x800BB9A4), CALLEE_CF18),
        "OSReport": (branch_target(dol, 0x800BB9CC), OSREPORT),
        "PPCHalt": (branch_target(dol, 0x800BB9D0), PPCHALT),
    }
    for key, (got, want) in checks.items():
        if got != want:
            raise AssertionError({"call target mismatch": key, "got": hex(got)})
    off730 = sda_offset(dol, 0x800C27B8)
    off780 = sda_offset(dol, 0x800C27D8)
    if WORD_780 - WORD_730 != off780 - off730:
        raise AssertionError("small-data offsets inconsistent")
    r13_value = WORD_730 - off730

    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    names = ("func_800C27AC", "func_800BB988")
    originals = {"func_800C27AC": PowerPCMachine(dol, {"orig_27ac": (0x800C27AC, "gpr")}),
                 "func_800BB988": PowerPCMachine(dol, {"orig_bb988": (0x800BB988, "gpr")})}
    candidates = PowerPCMachine(dol, {n: (0, None) for n in names}, elf=elf)
    state = {"events": [], "callee_word780": 0, "cf18_word_call": None}

    def hook(cpu, address, size, data):
        if address == CALLEE_03A8:
            state["events"].append(("03A8", cpu.reg_read(UC_PPC_REG_0 + 3)))
            cpu.mem_write(WORD_780, struct.pack(">I", state["callee_word780"]))
        elif address == CALLEE_CF18:
            state["events"].append(("CF18",))
        elif address == OSREPORT:
            state["events"].append(("OSReport", cpu.reg_read(UC_PPC_REG_0 + 3)))
        elif address == PPCHALT:
            state["events"].append(("PPCHalt",))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in list(originals.values()) + [candidates]:
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    def setup(machine, words, seed_regs=True):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(WORD_730, struct.pack(">I", words["730"]))
        cpu.mem_write(WORD_780, struct.pack(">I", words["780"]))
        cpu.mem_write(FLAG_9BC0, struct.pack(">I", words["9BC0"]))
        cpu.mem_write(WORD_81C4, struct.pack(">I", words["81C4"]))
        cpu.mem_write(MESSAGE, b"msg\x00")
        cpu.reg_write(UC_PPC_REG_13, r13_value)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)

    rng = random.Random(0x27AC)
    counts = {n: 0 for n in names}
    words_values = [0, 1, 0xFFFFFFFF, rng.getrandbits(32)]
    callee_values = [0, 1, rng.getrandbits(32)]
    for w730 in words_values:
        for w780 in words_values:
            for cw in callee_values:
                words = {"730": w730, "780": w780, "9BC0": 0, "81C4": 0}
                state["callee_word780"] = cw
                state["events"] = []
                setup(originals["func_800C27AC"], words)
                originals["func_800C27AC"].cpu.emu_start(0x800C27AC, STOP, count=100000)
                if originals["func_800C27AC"].cpu.reg_read(UC_PPC_REG_PC) != STOP:
                    raise AssertionError({"routine": "func_800C27AC", "reason": "no return"})
                expected = (originals["func_800C27AC"].cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                            struct.unpack(">I", bytes(originals["func_800C27AC"].cpu.mem_read(WORD_780, 4)))[0],
                            struct.unpack(">I", bytes(originals["func_800C27AC"].cpu.mem_read(WORD_730, 4)))[0])
                state["events"] = []
                setup(candidates, words)
                candidates.cpu.emu_start(candidates.symbols["func_800C27AC"], STOP, count=100000)
                actual = (candidates.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                          struct.unpack(">I", bytes(candidates.cpu.mem_read(WORD_780, 4)))[0],
                          struct.unpack(">I", bytes(candidates.cpu.mem_read(WORD_730, 4)))[0])
                if actual != expected:
                    raise AssertionError({"routine": "func_800C27AC", "words": [w730, w780, cw],
                                          "expected": expected, "actual": actual})
                counts["func_800C27AC"] += 1

    for w9bc0 in (0, 1, 0xFFFFFFFF):
        for w81c4 in (0x12345678, 0, 0x12345679, rng.getrandbits(32)):
            words = {"730": 0, "780": 0, "9BC0": w9bc0, "81C4": w81c4}
            state["events"] = []
            setup(originals["func_800BB988"], words)
            originals["func_800BB988"].cpu.emu_start(0x800BB988, STOP, count=100000)
            if originals["func_800BB988"].cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"routine": "func_800BB988", "reason": "no return"})
            expected = list(state["events"])
            state["events"] = []
            setup(candidates, words)
            candidates.cpu.emu_start(candidates.symbols["func_800BB988"], STOP, count=100000)
            actual = list(state["events"])
            if actual != expected:
                raise AssertionError({"routine": "func_800BB988", "words": [w9bc0, w81c4],
                                      "expected": expected, "actual": actual})
            counts["func_800BB988"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": counts, "dol_sha1": dol.sha1,
        "address": {"func_800C27AC": "0x800c27ac", "func_800BB988": "0x800bb988"},
        "routes": ["return via LR"],
        "scope": "Whole-routine differential checks. func_800C27AC: the small-data words at 0x80259730 and 0x80259780 (aligned through r13), the call to func_800C03A8 with 0x800F94F4 (intercepted; argument compared), a callee-controlled write to the second word, the return value and clearing of the second word. func_800BB988: the flag at 0x80189BC0 gates func_800BCF18 (intercepted), and a mismatch at 0x801F81C4 leads to OSReport (intercepted; argument compared) and PPCHalt (intercepted; event compared).",
        "dependencies": [
            {"name": "func_800C03A8", "address": "0x800c03a8", "treatment": "decoded from the DOL bl at 0x800C27D4; intercepted; argument compared; controlled write to 0x80259780"},
            {"name": "func_800BCF18", "address": "0x800bcf18", "treatment": "decoded from the DOL bl at 0x800BB9A4; intercepted; event compared"},
            {"name": "OSReport", "address": "0x8008a9b4", "treatment": "decoded from the DOL bl at 0x800BB9CC; intercepted; string argument compared"},
            {"name": "PPCHalt", "address": "0x80088400", "treatment": "decoded from the DOL bl at 0x800BB9D0; intercepted; event compared (the real halt is not executed)"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c27ac.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {sum(counts.values())} pristine-DOL whole-routine comparisons "
          f"(func_800C27AC {counts['func_800C27AC']}, func_800BB988 {counts['func_800BB988']})")


if __name__ == "__main__":
    main()
