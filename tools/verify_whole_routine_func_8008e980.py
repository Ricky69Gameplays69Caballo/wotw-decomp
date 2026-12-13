"""Differentially verify the whole original routine func_8008E980 (waiter-list drain with OSWakeupThread) against the
pristine DOL.

OSWakeupThread is intercepted at its call boundary; the wake events (ordered, with the waiter argument) and the
memory of the object and waiter nodes are compared.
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

NAME = "func_8008E980"
START = 0x8008E980
WAKE_CALL = 0x8008E9C8
WAKE = 0x8008DEAC
OBJECT, OBJECT_SIZE = 0x81000000, 0x300
NODE_BASE, NODE_STRIDE, NODE_COUNT = 0x81001000, 0x40, 5
NODE_REGION = NODE_STRIDE * NODE_COUNT
REPORT = ROOT / "build/research/whole-routine-func-8008e980-verification.json"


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


def build_case(rng):
    object_blob = bytearray(rng.getrandbits(8) for _ in range(OBJECT_SIZE))
    node_blob = bytearray(rng.getrandbits(8) for _ in range(NODE_REGION))
    count = rng.randrange(0, NODE_COUNT + 1)
    order = rng.sample(range(NODE_COUNT), count)
    head = 0
    if count:
        head = NODE_BASE + order[0] * NODE_STRIDE
        for position, index in enumerate(order):
            node = NODE_BASE + index * NODE_STRIDE
            off = index * NODE_STRIDE
            successor = NODE_BASE + order[position + 1] * NODE_STRIDE if position + 1 < count else 0
            struct.pack_into(">I", node_blob, off + 0x10, successor)
    struct.pack_into(">I", object_blob, 0x2F4, head)
    struct.pack_into(">I", object_blob, 0x2F8, rng.getrandbits(32))
    return bytes(object_blob), bytes(node_blob)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, WAKE_CALL) != WAKE:
        raise AssertionError({"call target": hex(branch_target(dol, WAKE_CALL))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address != WAKE:
            return
        state["events"].append(("wake", cpu.reg_read(UC_PPC_REG_3)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8E980)
    cases = [build_case(rng) for _ in range(400)]

    def run(machine, start, object_blob, node_blob):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(OBJECT, object_blob)
        cpu.mem_write(NODE_BASE, node_blob)
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)),
                bytes(cpu.mem_read(NODE_BASE, NODE_REGION)))

    for index, (object_blob, node_blob) in enumerate(cases):
        expected = run(original, START, object_blob, node_blob)
        actual = run(candidate, candidate.symbols[NAME], object_blob, node_blob)
        if actual != expected:
            raise AssertionError({"case": index, "expected_events": expected[0], "actual_events": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8008E980: the waiter list at object+0x2F4 (0 to 5 nodes, randomized order and fields) is drained; OSWakeupThread is intercepted at 0x8008E4AC and its ordered waiter arguments compared; the object (0x300 bytes) and the node region are compared in full after each run.",
        "dependencies": [
            {"name": "OSWakeupThread", "address": hex(WAKE), "treatment": "decoded from the DOL bl at 0x8008E9C8; intercepted; ordered waiter argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8008e980.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8008E980 whole-routine comparisons")


if __name__ == "__main__":
    main()
