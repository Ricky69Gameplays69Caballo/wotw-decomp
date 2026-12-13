"""Differentially verify the whole original routine func_800897C8 (first-fit allocator with split and allocated-list push) against the pristine DOL.

The routine makes no calls. The class table pointer at 0x802599E8 (through r13, base 0x802613A0) names a table at 0x81150000 with 12-byte
entries per class (free-list head at +4, allocated-list head at +8). Eight free blocks at 0x81160000 + k * 0x100 form a random, consistent
doubly linked list (prev at +0, next at +4, size at +8) in the class's free list, with sizes 0x20 to 0x100 so that splits stay inside their
block. The allocated-list head is zero or a dummy node at 0x81170000. Requests are 0 to 0x120 bytes. The return value, the table, the
eight blocks and the dummy node are compared in full after each run.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800897C8"
START = 0x800897C8
R13 = 0x802613A0
CLASS_POINTER = 0x802599E8
TABLE, TABLE_SIZE = 0x81150000, 0x24
NODES, NODE_STRIDE, NODE_COUNT = 0x81160000, 0x100, 8
DUMMY = 0x81170000
REPORT = ROOT / "build/research/whole-routine-func-800897c8-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def node(index):
    return NODES + index * NODE_STRIDE


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0x897C8)
    sizes_choice = [0x20, 0x40, 0x60, 0x80, 0xC0, 0x100]
    cases = []
    for _ in range(96):
        klass = rng.randrange(0, 2)
        count = rng.randrange(0, NODE_COUNT + 1)
        order = rng.sample(range(NODE_COUNT), count)
        sizes = {k: rng.choice(sizes_choice) for k in range(NODE_COUNT)}
        allocated_dummy = rng.random() < 0.5
        request = rng.randrange(0, 0x121)
        cases.append((klass, order, sizes, allocated_dummy, request, rng.getrandbits(32)))

    def run(machine, start, klass, order, sizes, allocated_dummy, request, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(CLASS_POINTER, TABLE.to_bytes(4, "big"))
        table = bytearray(local.getrandbits(8) for _ in range(TABLE_SIZE))
        head = node(order[0]) if order else 0
        allocated = DUMMY if allocated_dummy else 0
        table[klass * 12 + 4:klass * 12 + 8] = head.to_bytes(4, "big")
        table[klass * 12 + 8:klass * 12 + 12] = allocated.to_bytes(4, "big")
        cpu.mem_write(TABLE, bytes(table))
        blocks = bytearray(local.getrandbits(8) for _ in range(NODE_COUNT * NODE_STRIDE))
        for position, index in enumerate(order):
            base = index * NODE_STRIDE
            previous_link = node(order[position - 1]) if position > 0 else 0
            next_link = node(order[position + 1]) if position + 1 < len(order) else 0
            blocks[base:base + 4] = previous_link.to_bytes(4, "big")
            blocks[base + 4:base + 8] = next_link.to_bytes(4, "big")
            blocks[base + 8:base + 12] = sizes[index].to_bytes(4, "big")
        cpu.mem_write(NODES, bytes(blocks))
        cpu.mem_write(DUMMY, bytes(local.getrandbits(8) for _ in range(0x40)))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_3, klass)
        cpu.reg_write(UC_PPC_REG_4, request)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, bytes(cpu.mem_read(TABLE, TABLE_SIZE)),
            bytes(cpu.mem_read(NODES, NODE_COUNT * NODE_STRIDE)), bytes(cpu.mem_read(DUMMY, 0x40)))

    outcomes = {"none": 0, "split": 0, "whole": 0}
    for index_case, (klass, order, sizes, allocated_dummy, request, seed) in enumerate(cases):
        expected = run(original, START, klass, order, sizes, allocated_dummy, request, seed)
        actual = run(candidate, candidate.symbols[NAME], klass, order, sizes, allocated_dummy, request, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "request": request, "expected": expected[0], "actual": actual[0]})
        if expected[0] == 0:
            outcomes["none"] += 1
        else:
            block = expected[0] - 0x20
            index = (block - NODES) // NODE_STRIDE
            outcomes["split" if sizes[index] - ((request + 0x3F) & ~0x1F) >= 0x40 else "whole"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800897C8: 96 cases with random consistent free lists of up to eight 0x20 to 0x100-byte blocks in class 0 or 1, the allocated-list head zero or a dummy node, and requests of 0 to 0x120 bytes. The routine makes no calls. The return value, the class table, the eight blocks and the dummy node are compared in full. Outcomes: " + json.dumps(outcomes) + ".",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800897c8.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800897C8 whole-routine comparisons; outcomes {outcomes}")


if __name__ == "__main__":
    main()
