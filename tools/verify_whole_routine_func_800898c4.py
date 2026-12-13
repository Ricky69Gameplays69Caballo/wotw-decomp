"""Differentially verify the whole original routine func_800898C4 (list-node unlink) against the pristine DOL.

The original reads its table pointer through r13 (small-data addressing of 0x802599E8); the verifier sets r13 to the
value that makes that reference resolve to 0x802599E8. func_8008971C is intercepted at its call boundary with a
scripted return value. The table entries, the node pool and the table-pointer word are compared in full.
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

NAME = "func_800898C4"
START = 0x800898C4
HELPER_CALL, HELPER = 0x80089924, 0x8008971C
SDA_OFFSET = -0x79B8              # lwz r4, 0x8648(r13) reads 0x802599E8
R13 = 0x802599E8 - SDA_OFFSET
GLOBAL = 0x802599E8
TABLE = 0x81050000
POOL = 0x81051000
POOL_NODES = 4
REPORT = ROOT / "build/research/whole-routine-func-800898c4-verification.json"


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
    if branch_target(dol, HELPER_CALL) != HELPER:
        raise AssertionError({"call target": hex(branch_target(dol, HELPER_CALL))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "script": []}

    def hook(cpu, address, size, data):
        if address != HELPER:
            return
        value = state["script"].pop(0) if state["script"] else 0x11223344
        state["events"].append(("helper", cpu.reg_read(UC_PPC_REG_3)))
        cpu.reg_write(UC_PPC_REG_0 + 3, value)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x898C4)
    cases = []
    for _ in range(160):
        seed = rng.getrandbits(32)
        index = rng.randrange(0, 4)
        argument = rng.choice([POOL + 0x20 + k * 0x40 for k in range(POOL_NODES)])
        cases.append((seed, index, argument))

    def run(machine, start, seed, index, argument):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        pool = [POOL + k * 0x40 for k in range(POOL_NODES)]
        nodes = bytearray(local.getrandbits(8) for _ in range(POOL_NODES * 0x40))
        for k in range(POOL_NODES):
            link_next = local.choice(pool + [0])
            link_prev = local.choice(pool + [0])
            struct.pack_into(">II", nodes, k * 0x40, link_next, link_prev)
        table = bytearray(local.getrandbits(8) for _ in range(4 * 12))
        for entry in range(4):
            struct.pack_into(">I", table, entry * 12 + 4, local.choice(pool + [0, local.getrandbits(32)]))
            struct.pack_into(">I", table, entry * 12 + 8, local.choice(pool + [0]))
        cpu.mem_write(POOL, bytes(nodes))
        cpu.mem_write(TABLE, bytes(table))
        cpu.mem_write(GLOBAL, struct.pack(">I", TABLE))
        state["script"] = [local.getrandbits(32) for _ in range(1)]
        cpu.reg_write(UC_PPC_REG_3, index)
        cpu.reg_write(UC_PPC_REG_4, argument)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(GLOBAL, 4)), bytes(cpu.mem_read(TABLE, 48)),
                bytes(cpu.mem_read(POOL, POOL_NODES * 0x40)))

    for index_case, (seed, index, argument) in enumerate(cases):
        expected = run(original, START, seed, index, argument)
        actual = run(candidate, candidate.symbols[NAME], seed, index, argument)
        if actual != expected:
            raise AssertionError({"case": index_case, "index": index, "argument": hex(argument),
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800898C4: 160 unlink cases over four table entries and node pool members (including null neighbours, head and tail removal). The table pointer is read through r13 set to the small-data base for 0x802599E8. func_8008971C is intercepted with its argument compared and a scripted result. The table pointer, the 48-byte entry table and the 256-byte node pool are compared in full.",
        "dependencies": [
            {"name": "func_8008971C", "address": hex(HELPER), "treatment": "decoded from the DOL bl at 0x80089924; intercepted; scripted result; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800898c4.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800898C4 whole-routine comparisons")


if __name__ == "__main__":
    main()
