"""Differentially verify the whole original routine func_800AE1CC against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800AE1CC"
START = 0x800AE1CC
C6FC8, ACF24 = 0x800C6FC8, 0x800ACF24
CALL_SITES = {0x800AE200: C6FC8, 0x800AE208: ACF24, 0x800AE218: C6FC8}
OBJECT = 0x81350000
REPORT = ROOT / "build/research/whole-routine-func-800ae1cc-verification.json"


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


def setup(machine, object_bytes, flags):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(OBJECT, object_bytes)
    cpu.reg_write(UC_PPC_REG_3, OBJECT)
    cpu.reg_write(UC_PPC_REG_4, flags)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    for site, target in CALL_SITES.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target mismatch": hex(site)})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == C6FC8:
            # Two call shapes share this callee: (word0, diff) and (object). The first argument tells them apart.
            state["events"].append(("c6fc8", cpu.reg_read(UC_PPC_REG_0 + 3)))
        elif address == ACF24:
            state["events"].append(("acf24", cpu.reg_read(UC_PPC_REG_0 + 3), cpu.reg_read(UC_PPC_REG_0 + 4)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xAE1CC)
    cases = []
    for word0 in (0, 1, rng.getrandbits(32) | 1):
        for delta in (0, 1, 0x7F, 0x80, 0x81, 0x1000, 0xFFFFFFF0):
            for flags in (0, 1, 2, 3):
                word3 = (word0 + delta) & 0xFFFFFFFF
                body = bytearray(rng.getrandbits(8) for _ in range(0x20))
                struct.pack_into(">I", body, 0, word0)
                struct.pack_into(">I", body, 0xC, word3)
                cases.append((bytes(body), flags))

    for object_bytes, flags in cases:
        state["events"] = []
        setup(original, object_bytes, flags)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "original did not return", "flags": flags})
        expected = (list(state["events"]), bytes(original.cpu.mem_read(OBJECT, 0x20)))

        state["events"] = []
        setup(candidate, object_bytes, flags)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = (list(state["events"]), bytes(candidate.cpu.mem_read(OBJECT, 0x20)))
        if actual != expected:
            raise AssertionError({"flags": flags, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800AE1CC: the object word 0 gates the diff path; diff = word[3] - word[0] selects func_800ACF24 (diff <= 0x80, unsigned) or func_800C6FC8 with (word0, diff); flags bit 0 adds a func_800C6FC8(object) call. Both callees are intercepted; the first argument of each call and the second argument of func_800ACF24 are compared in order, and the 32-byte object block is compared.",
        "dependencies": [
            {"name": "func_800C6FC8", "address": hex(C6FC8), "treatment": "decoded from the DOL bl sites 0x800AE200 and 0x800AE218 (two argument shapes); intercepted; first argument compared"},
            {"name": "func_800ACF24", "address": hex(ACF24), "treatment": "decoded from the DOL bl at 0x800AE208; intercepted; both arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800ae1cc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800AE1CC whole-routine comparisons")


if __name__ == "__main__":
    main()
