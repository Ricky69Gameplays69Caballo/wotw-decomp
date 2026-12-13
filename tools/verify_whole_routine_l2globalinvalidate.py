"""Differentially verify the whole original routine L2GlobalInvalidate (L2 cache invalidate sequence) against the pristine DOL.

The L2 control register accessors PPCMfl2cr and PPCMtl2cr, and the debug print DBPrintf, are intercepted at their call
boundaries. PPCMfl2cr returns a scripted sequence of register values (per case, 0 to 6 values, with random busy bits),
and returns zero once the script is exhausted, so both busy-wait loops terminate. Every write, every read and every
print is recorded in order and compared. The four bl sites into the intercepted callees are decoded and asserted.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "L2GlobalInvalidate"
START = 0x80089E58
MFL2CR, MTL2CR, DBPRINTF = 0x800883E0, 0x800883E8, 0x800928AC
FORMAT = 0x80184BB0
CALLS = {0x80089E6C: MFL2CR, 0x80089E7C: MFL2CR, 0x80089E84: MTL2CR, 0x80089E90: MFL2CR,
    0x80089EA0: MFL2CR, 0x80089EA8: MTL2CR, 0x80089ECC: MFL2CR, 0x80089EC8: DBPRINTF}
REPORT = ROOT / "build/research/whole-routine-l2globalinvalidate-verification.json"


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
    state = {"events": [], "reads": []}

    def hook(cpu, address, size, data):
        if address == MFL2CR:
            value = state["reads"].pop(0) if state["reads"] else 0
            state["events"].append(("read", value))
            cpu.reg_write(UC_PPC_REG_3, value)
        elif address == MTL2CR:
            state["events"].append(("write", cpu.reg_read(UC_PPC_REG_3)))
        elif address == DBPRINTF:
            state["events"].append(("print", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x12F1)
    cases = []
    for _ in range(96):
        reads = [rng.getrandbits(32) | (rng.getrandbits(1)) for _ in range(rng.randrange(0, 7))]
        cases.append(reads)

    def run(machine, start, reads):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["reads"] = list(reads)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return list(state["events"])

    for index_case, reads in enumerate(cases):
        expected = run(original, START, reads)
        actual = run(candidate, candidate.symbols[NAME], reads)
        if actual != expected:
            raise AssertionError({"case": index_case, "reads": reads, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of L2GlobalInvalidate: 96 cases with 0 to 6 scripted control-register reads (random busy bits; zero after the script ends so the busy-wait loops terminate). Every register write, read and debug print is recorded in order and compared. Hardware is modeled only as this script; the sync instructions are not modeled.",
        "dependencies": [
            {"name": "PPCMfl2cr", "address": hex(MFL2CR), "treatment": "decoded from DOL bl sites; intercepted; scripted reads"},
            {"name": "PPCMtl2cr", "address": hex(MTL2CR), "treatment": "decoded from DOL bl sites; intercepted; written values compared"},
            {"name": "DBPrintf", "address": hex(DBPRINTF), "treatment": "decoded from DOL bl at 0x80089EC8; intercepted; format pointer compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_l2globalinvalidate.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL L2GlobalInvalidate whole-routine comparisons")


if __name__ == "__main__":
    main()
