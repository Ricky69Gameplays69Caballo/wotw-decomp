"""Differentially verify the whole original routine func_800D1450 (doubly linked list unlink) against the pristine DOL.

The routine makes no calls. Each case builds a valid list of 1 to 6 fixture nodes with head, tail and cursor globals,
removes a random member node, and compares the three globals and the node block after the run. Node +0x38 is the next
link and +0x3C the previous link.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800D1450"
START = 0x800D1450
R13 = 0x802613A0
HEAD, TAIL, CURSOR = 0x80259EDC, 0x80259ED8, 0x80259EE0
GLOBALS_BASE, GLOBALS_SIZE = 0x80259ED8, 0x0C
NODE_BASE, NODE_STRIDE, NODE_COUNT = 0x81130100, 0x40, 8
NODE_SIZE = NODE_STRIDE * NODE_COUNT
REPORT = ROOT / "build/research/whole-routine-func-800d1450-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0x1450)
    cases = []
    for _ in range(96):
        length = rng.randrange(1, 7)
        order = rng.sample(range(NODE_COUNT), length)
        removed = rng.randrange(length)
        cursor = rng.choice([None] + order)
        seed = rng.getrandbits(32)
        cases.append((order, removed, cursor, seed))

    def node_address(index):
        return NODE_BASE + index * NODE_STRIDE

    def run(machine, start, order, removed, cursor, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(NODE_BASE, bytes(local.getrandbits(8) for _ in range(NODE_SIZE)))
        # Each node's links follow the list order; the head's previous link and the tail's next link are zero.
        for position, index in enumerate(order):
            node = node_address(index)
            next_link = node_address(order[position + 1]) if position + 1 < len(order) else 0
            previous_link = node_address(order[position - 1]) if position > 0 else 0
            cpu.mem_write(node + 0x38, next_link.to_bytes(4, "big"))
            cpu.mem_write(node + 0x3C, previous_link.to_bytes(4, "big"))
        head = node_address(order[0])
        tail = node_address(order[-1])
        cpu.mem_write(HEAD, head.to_bytes(4, "big"))
        cpu.mem_write(TAIL, tail.to_bytes(4, "big"))
        cursor_address = 0 if cursor is None else node_address(cursor)
        cpu.mem_write(CURSOR, cursor_address.to_bytes(4, "big"))
        node = node_address(order[removed])
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_3, node)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (bytes(cpu.mem_read(GLOBALS_BASE, GLOBALS_SIZE)), bytes(cpu.mem_read(NODE_BASE, NODE_SIZE)))

    for index_case, (order, removed, cursor, seed) in enumerate(cases):
        expected = run(original, START, order, removed, cursor, seed)
        actual = run(candidate, candidate.symbols[NAME], order, removed, cursor, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "order": order, "removed": removed, "cursor": cursor})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800D1450: 96 cases, each a valid list of 1 to 6 fixture nodes with head, tail and cursor globals, removing a random member. The routine makes no calls. The 12-byte global block and the 0x200-byte node block are compared in full.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800d1450.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800D1450 whole-routine comparisons")


if __name__ == "__main__":
    main()
