"""Differentially verify the whole original routine func_800BF854 (bounded event-table append) against the pristine DOL.

func_800BFC30 (a verified whole routine) is intercepted at its call boundary; the call is recorded. The table block at
0x802583F8 (count, counter and the 128-entry array) is randomized and compared in full after each run.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BF854"
START = 0x800BF854
CALL, CALLEE = 0x800BF870, 0x800BFC30
BASE, BLOCK_SIZE = 0x802583F8, 0x540
REPORT = ROOT / "build/research/whole-routine-func-800bf854-verification.json"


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
    if branch_target(dol, CALL) != CALLEE:
        raise AssertionError({"call target": hex(branch_target(dol, CALL))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address != CALLEE:
            return
        state["events"].append(("bfc30", cpu.reg_read(UC_PPC_REG_3)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xBF854)
    counts = [0, 1, 0x7E, 0x7F, 0x80, 0x81, 0xFFFFFFFF]
    cases = [(c, a1, a2, rng.getrandbits(32)) for c in counts for a1 in (0x11111111, rng.getrandbits(32))
             for a2 in (0, 1)]
    cases += [(rng.getrandbits(8), rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)) for _ in range(48)]

    def run(machine, start, count, a1, a2, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        block = bytearray(local.getrandbits(8) for _ in range(BLOCK_SIZE))
        struct.pack_into(">I", block, 0x10, count)
        struct.pack_into(">I", block, 0x1C, local.getrandbits(32))
        cpu.mem_write(BASE, bytes(block))
        cpu.reg_write(UC_PPC_REG_3, a1)
        cpu.reg_write(UC_PPC_REG_4, a2)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(BASE, BLOCK_SIZE)))

    for index, (count, a1, a2, seed) in enumerate(cases):
        expected = run(original, START, count, a1, a2, seed)
        actual = run(candidate, candidate.symbols[NAME], count, a1, a2, seed)
        if actual != expected:
            raise AssertionError({"case": index, "count": hex(count), "a1": hex(a1), "a2": a2,
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BF854: counts 0, 1, 0x7E to 0x81 and 0xFFFFFFFF with random a1 and a2 (zero and nonzero), plus random cases. func_800BFC30 is intercepted at 0x800BFC30 and its call recorded. The 0x540-byte table block at 0x802583F8 (count, counter and 128-entry array) is compared in full.",
        "dependencies": [
            {"name": "func_800BFC30", "address": hex(CALLEE), "treatment": "decoded from the DOL bl at 0x800BF870; intercepted; call compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bf854.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BF854 whole-routine comparisons")


if __name__ == "__main__":
    main()
