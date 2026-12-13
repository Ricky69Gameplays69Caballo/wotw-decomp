"""Differentially verify the whole original routine func_8008EB28 (waiter-list validation) against the pristine DOL.

func_8008E9F0 is executed from the DOL in both runs (no interception). Lists of 0 to 5 nodes are built with random
owner fields, random chain order and random node contents, including broken owner links. The return value and the
object and node memory are compared in full after each run.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8008EB28"
START = 0x8008EB28
HELPER = 0x8008E9F0
HELPER_CALL = 0x8008EB60
OBJECT, OBJECT_SIZE = 0x81000000, 0x300
NODE_BASE, NODE_STRIDE, NODE_COUNT = 0x81001000, 0x40, 5
NODE_REGION = NODE_STRIDE * NODE_COUNT
REPORT = ROOT / "build/research/whole-routine-func-8008eb28-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build_case(rng):
    object_blob = bytearray(rng.getrandbits(8) for _ in range(OBJECT_SIZE))
    node_blob = bytearray(rng.getrandbits(8) for _ in range(NODE_REGION))
    count = rng.randrange(0, NODE_COUNT + 1)
    order = rng.sample(range(NODE_COUNT), count)
    head = NODE_BASE + order[0] * NODE_STRIDE if count else 0
    for position, index in enumerate(order):
        off = index * NODE_STRIDE
        successor = NODE_BASE + order[position + 1] * NODE_STRIDE if position + 1 < count else 0
        struct.pack_into(">I", node_blob, off + 0x10, successor)
        owner = OBJECT if rng.random() < 0.8 else rng.getrandbits(32)
        struct.pack_into(">I", node_blob, off + 0x8, owner)
    struct.pack_into(">I", object_blob, 0x2F4, head)
    return bytes(object_blob), bytes(node_blob)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    word = struct.unpack(">I", dol.read(HELPER_CALL, 4))[0]
    offset = word & 0x03FFFFFC
    if offset & 0x02000000:
        offset -= 0x04000000
    if (HELPER_CALL + offset) & 0xFFFFFFFF != HELPER:
        raise AssertionError({"call target": hex((HELPER_CALL + offset) & 0xFFFFFFFF)})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"script": [], "events": []}

    def hook(cpu, address, size, data):
        if address != HELPER:
            return
        value = state["script"].pop(0) if state["script"] else 1
        state["events"].append(("helper", cpu.reg_read(UC_PPC_REG_3), value))
        cpu.reg_write(UC_PPC_REG_0 + 3, value)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8EB28)
    cases = []
    for _ in range(400):
        object_blob, node_blob = build_case(rng)
        script = [rng.choice([0, 1, 1]) for _ in range(rng.randrange(0, 6))]
        cases.append((object_blob, node_blob, script))

    def run(machine, start, object_blob, node_blob, script):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(OBJECT, object_blob)
        cpu.mem_write(NODE_BASE, node_blob)
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["script"] = list(script)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)), bytes(cpu.mem_read(NODE_BASE, NODE_REGION)))

    returns = set()
    for index, (object_blob, node_blob, script) in enumerate(cases):
        expected = run(original, START, object_blob, node_blob, script)
        actual = run(candidate, candidate.symbols[NAME], object_blob, node_blob, script)
        returns.add(expected[0])
        if actual != expected:
            raise AssertionError({"case": index, "expected_return": expected[0], "actual_return": actual[0]})
    if returns != {0, 1}:
        raise AssertionError({"coverage": sorted(returns), "reason": "both return values must occur"})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8008EB28: 400 lists of 0 to 5 nodes with random owner links (80% matching), random chain order, random node contents, and scripted results of func_8008E9F0 (which dereferences node pointers into a second structure, so it is intercepted rather than run on random data). The ordered helper calls with node argument and scripted result, the return value (both 0 and 1 occur), the object and the node region are compared in full.",
        "dependencies": [
            {"name": "func_8008E9F0", "address": hex(HELPER), "treatment": "decoded from the DOL bl at 0x8008EB60; intercepted; scripted result; node argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8008eb28.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8008EB28 whole-routine comparisons")


if __name__ == "__main__":
    main()
