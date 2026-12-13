"""Differentially verify the whole original routine func_800ACF24 (table-slot exchange through a node pointer) against the
pristine DOL.

func_80088140 is intercepted and returns a scripted node pointer P, whose node link (P+4) is set to a node N whose link
points to a second node Q; all are in a RAM region. The stack-staged round trip is internal to the original, so the
comparison is on the observable state: the return event, the table slot (0x80188344 + index), the word at argument1 and
the node memory. Stack contents are not compared (they are internal temporaries).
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

NAME = "func_800ACF24"
START = 0x800ACF24
GET_NODE = 0x80088140
GET_NODE_CALL = 0x800ACF3C
TABLE, TABLE_SIZE = 0x80188344, 0x40
REGION, REGION_SIZE = 0x81090000, 0x400
REPORT = ROOT / "build/research/whole-routine-func-800acf24-verification.json"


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
    if branch_target(dol, GET_NODE_CALL) != GET_NODE:
        raise AssertionError({"call target": hex(branch_target(dol, GET_NODE_CALL))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "node": 0}

    def hook(cpu, address, size, data):
        if address == GET_NODE:
            state["events"].append(("get_node",))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["node"])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xACF24)
    pool = [REGION + 0x40 * k for k in range(12)]
    cases = []
    for _ in range(96):
        a1 = rng.choice(pool) + 0x200
        a2 = rng.randrange(1, 65)
        seed = rng.getrandbits(32)
        cases.append((a1, a2, seed))

    def run(machine, start, a1, a2, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        region = bytearray(local.getrandbits(8) for _ in range(REGION_SIZE))
        # Node P at pool[0] with P+4 = N (pool[1]); node N with N+4 = Q (pool[2]); Q+0 = a pool address.
        p, n, q = pool[0], pool[1], pool[2]
        struct.pack_into(">I", region, p - REGION + 4, n)
        struct.pack_into(">I", region, n - REGION + 4, q)
        struct.pack_into(">I", region, q - REGION, local.choice(pool))
        cpu.mem_write(REGION, bytes(region))
        table = bytearray(local.getrandbits(8) for _ in range(TABLE_SIZE))
        cpu.mem_write(TABLE, bytes(table))
        state["node"] = p
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_3, a1)
        cpu.reg_write(UC_PPC_REG_4, a2)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(REGION, REGION_SIZE)),
                bytes(cpu.mem_read(TABLE, TABLE_SIZE)), bytes(cpu.mem_read(a1, 4)))

    for index, (a1, a2, seed) in enumerate(cases):
        expected = run(original, START, a1, a2, seed)
        actual = run(candidate, candidate.symbols[NAME], a1, a2, seed)
        if actual != expected:
            raise AssertionError({"case": index, "a1": hex(a1), "a2": a2,
                "expected_events": expected[0], "actual_events": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800ACF24: 96 cases with argument2 in 1..64 and argument1 pointing into a RAM region. func_80088140 is intercepted with a scripted node pointer whose node links are randomized within the region. Compared: the call, the 0x40-byte table slots at 0x80188344, the word at argument1, and the full node region. The stack-staged temporaries (internal to the original) are not compared; the net node-link effect is that the link is unchanged.",
        "dependencies": [
            {"name": "func_80088140", "address": hex(GET_NODE), "treatment": "decoded from the DOL bl at 0x800ACF3C; intercepted; scripted node pointer"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800acf24.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800ACF24 whole-routine comparisons")


if __name__ == "__main__":
    main()
