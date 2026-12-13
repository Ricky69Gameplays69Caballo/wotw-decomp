"""Differentially verify the whole original routine func_800C1BCC (object setup, the counterpart of func_800C1C6C) against the pristine DOL.

func_800CFDF8 and func_800CCB28 are intercepted at their call boundaries; their arguments are recorded in order. The bl sites are
decoded from the DOL and asserted: 0x800C1BFC and 0x800C1C30 (func_800CFDF8), 0x800C1C14 and 0x800C1C48 (func_800CCB28). The two
object pointers are null or valid object blocks, and each object's word at +4 is null or a valid inner pointer. The flag at
0x8025975C, the 0x80204960 block, the 0x80204978 word, and the object blocks are compared in full after each run.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C1BCC"
START = 0x800C1BCC
FD8, CCB28 = 0x800CFDF8, 0x800CCB28
CALLS = {0x800C1BFC: FD8, 0x800C1C30: FD8, 0x800C1C14: CCB28, 0x800C1C48: CCB28}
R13 = 0x802613A0
FLAG = 0x8025975C
STATE_BASE, STATE_SIZE = 0x80204960, 0x80
WORD_97C = 0x8020497C
OBJECT_A_PTR, OBJECT_B_PTR = 0x80204A24, 0x80204A28
OBJECT_BASE, OBJECT_SIZE = 0x81130100, 0x400
REPORT = ROOT / "build/research/whole-routine-func-800c1bcc-verification.json"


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
    for site, target in CALLS.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == FD8:
            state["events"].append(("fd8", cpu.reg_read(UC_PPC_REG_3)))
        elif address == CCB28:
            state["events"].append(("ccb28", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x1BCC)
    cases = []
    for _ in range(96):
        object_a = OBJECT_BASE + rng.randrange(0, 4) * 0x40 if rng.random() < 0.7 else 0
        object_b = OBJECT_BASE + 0x200 + rng.randrange(0, 4) * 0x40 if rng.random() < 0.7 else 0
        inner_a = OBJECT_BASE + 0x300 + rng.randrange(0, 4) * 0x10 if rng.random() < 0.6 else 0
        inner_b = OBJECT_BASE + 0x300 + rng.randrange(0, 4) * 0x10 if rng.random() < 0.6 else 0
        cases.append((object_a, object_b, inner_a, inner_b, rng.getrandbits(32), rng.getrandbits(32)))

    def run(machine, start, object_a, object_b, inner_a, inner_b, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        cpu.mem_write(FLAG, local.getrandbits(32).to_bytes(4, "big"))
        cpu.mem_write(STATE_BASE, bytes(local.getrandbits(8) for _ in range(STATE_SIZE)))
        cpu.mem_write(WORD_97C, local.getrandbits(32).to_bytes(4, "big"))
        cpu.mem_write(OBJECT_BASE, bytes(local.getrandbits(8) for _ in range(OBJECT_SIZE)))
        for pointer_word, obj, inner in ((OBJECT_A_PTR, object_a, inner_a), (OBJECT_B_PTR, object_b, inner_b)):
            cpu.mem_write(pointer_word, obj.to_bytes(4, "big"))
            if obj:
                cpu.mem_write(obj + 4, inner.to_bytes(4, "big"))
                cpu.mem_write(obj + 8, local.getrandbits(32).to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(FLAG, 4)), bytes(cpu.mem_read(STATE_BASE, STATE_SIZE)),
            bytes(cpu.mem_read(WORD_97C, 4)), bytes(cpu.mem_read(OBJECT_BASE, OBJECT_SIZE)))

    for index_case, (object_a, object_b, inner_a, inner_b, _unused, seed) in enumerate(cases):
        expected = run(original, START, object_a, object_b, inner_a, inner_b, seed)
        actual = run(candidate, candidate.symbols[NAME], object_a, object_b, inner_a, inner_b, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C1BCC: 96 cases with object pointers null or valid, inner pointers null or valid, and random flag and state words. func_800CFDF8 and func_800CCB28 are intercepted with ordered arguments compared. The flag, the 0x80204960 block, the 0x8020497C word and the object block are compared in full.",
        "dependencies": [
            {"name": "func_800CFDF8", "address": hex(FD8), "treatment": "decoded from DOL bl at 0x800C1BFC and 0x800C1C30; intercepted; argument compared"},
            {"name": "func_800CCB28", "address": hex(CCB28), "treatment": "decoded from DOL bl at 0x800C1C14 and 0x800C1C48; intercepted; arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c1bcc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C1BCC whole-routine comparisons")


if __name__ == "__main__":
    main()
