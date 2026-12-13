"""Differentially verify the whole original routine func_800C59C0 (conditional table-row copy) against the pristine DOL.

func_800C03A8 and func_800C4C84 are intercepted at their call boundaries; the arguments are recorded in order, and
func_800C4C84 returns a scripted index (-1 to 4). The flag at 0x80259730 (through r13, base 0x802613A0) and the table
(0x8020741C onward, 100-byte rows) are randomized and compared in full after each run.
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

NAME = "func_800C59C0"
START = 0x800C59C0
CALLS = {0x800C59F0: 0x800C03A8, 0x800C59F8: 0x800C4C84}
HELPER, INDEX_FN = 0x800C03A8, 0x800C4C84
R13 = 0x802613A0
FLAG = 0x80259730
TABLE, TABLE_SIZE = 0x8020741C, 0x600
REPORT = ROOT / "build/research/whole-routine-func-800c59c0-verification.json"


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
    state = {"events": [], "index": 0}

    def hook(cpu, address, size, data):
        if address == HELPER:
            state["events"].append(("helper", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == INDEX_FN:
            state["events"].append(("index", cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["index"] & 0xFFFFFFFF)
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xC59C0)
    cases = []
    for _ in range(96):
        flag = rng.choice([0, 1, 1, rng.getrandbits(32)])
        index = rng.choice([-1, 0, 1, 2, 3, 4, rng.randrange(-3, 5)])
        flags = [rng.choice([0, 1, 2]) for _ in range(5)]
        argument1 = rng.getrandbits(32)
        argument2 = 0x81130000 + rng.randrange(0, 4) * 16
        seed = rng.getrandbits(32)
        cases.append((flag, index, flags, argument1, argument2, seed))

    def run(machine, start, flag, index, flags, argument1, argument2, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(FLAG, flag.to_bytes(4, "big"))
        table = bytearray(local.getrandbits(8) for _ in range(TABLE_SIZE))
        for row, value in enumerate(flags):
            struct.pack_into(">I", table, 0x5C + row * 100, value)
        cpu.mem_write(TABLE, bytes(table))
        cpu.mem_write(argument2, bytes(local.getrandbits(8) for _ in range(12)))
        state["index"] = index
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_3, argument1)
        cpu.reg_write(UC_PPC_REG_4, argument2)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(TABLE, TABLE_SIZE)), bytes(cpu.mem_read(argument2, 12)))

    for index_case, (flag, index, flags, argument1, argument2, seed) in enumerate(cases):
        expected = run(original, START, flag, index, flags, argument1, argument2, seed)
        actual = run(candidate, candidate.symbols[NAME], flag, index, flags, argument1, argument2, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "flag": hex(flag), "index": index,
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C59C0: 96 cases with the r13 flag zero and nonzero, indices -1 to 4 (scripted), per-row flags zero, one and two, and random argument records. func_800C03A8 and func_800C4C84 are intercepted with ordered arguments compared. The 0x600-byte table and the 12-byte argument record are compared in full.",
        "dependencies": [
            {"name": "func_800C03A8", "address": hex(HELPER), "treatment": "decoded from the DOL bl at 0x800C59F0; intercepted; arguments compared"},
            {"name": "func_800C4C84", "address": hex(INDEX_FN), "treatment": "decoded from the DOL bl at 0x800C59F8; intercepted; scripted index"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c59c0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C59C0 whole-routine comparisons")


if __name__ == "__main__":
    main()
