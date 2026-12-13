"""Differentially verify the whole original routine func_8008DFB0 (doubly linked list validation) against the pristine DOL.

The routine makes no calls. Each case places eight fixture nodes (0x300 bytes apart, links at +0x2E0 and +0x2E4), builds
random previous and next links, and passes a pair whose two words name random or chain ends. Previous links always point to
lower-indexed nodes, so the backward walk terminates; next links are free, so the consistency checks can fail. The return
value and the whole node block are compared after each run.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8008DFB0"
START = 0x8008DFB0
NODE_BASE, NODE_STRIDE, NODE_COUNT = 0x81130100, 0x300, 8
PAIR = 0x81131A00
NODES_SIZE = NODE_STRIDE * NODE_COUNT
REPORT = ROOT / "build/research/whole-routine-func-8008dfb0-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def node(index):
    return NODE_BASE + index * NODE_STRIDE


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0xDFB0)
    cases = []
    for _ in range(96):
        length = rng.randrange(0, NODE_COUNT + 1)
        order = rng.sample(range(NODE_COUNT), length)
        previous = [None] * NODE_COUNT
        following = [None] * NODE_COUNT
        for position, index in enumerate(order):
            previous[index] = order[position - 1] if position > 0 else None
            following[index] = order[position + 1] if position + 1 < length else None
        # Random mutations: previous links may only move to lower indices (keeps the walk finite); next links are free.
        for index in range(NODE_COUNT):
            if rng.random() < 0.15:
                lower = [j for j in range(index)]
                previous[index] = rng.choice([None] + lower) if lower else None
            if rng.random() < 0.15:
                following[index] = rng.choice([None] + list(range(NODE_COUNT)))
        def pick_end():
            choice = rng.random()
            if choice < 0.2 or not order:
                return None
            if choice < 0.7:
                return order[0] if rng.random() < 0.5 else order[-1]
            return rng.randrange(NODE_COUNT)
        first, second = pick_end(), pick_end()
        seed = rng.getrandbits(32)
        cases.append((previous, following, first, second, seed))

    def run(machine, start, previous, following, first, second, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        block = bytearray(local.getrandbits(8) for _ in range(NODES_SIZE))
        cpu.mem_write(NODE_BASE, bytes(block))
        for index in range(NODE_COUNT):
            base = node(index)
            prev_value = 0 if previous[index] is None else node(previous[index])
            next_value = 0 if following[index] is None else node(following[index])
            cpu.mem_write(base + 0x2E0, prev_value.to_bytes(4, "big"))
            cpu.mem_write(base + 0x2E4, next_value.to_bytes(4, "big"))
        first_value = 0 if first is None else node(first)
        second_value = 0 if second is None else node(second)
        cpu.mem_write(PAIR, first_value.to_bytes(4, "big"))
        cpu.mem_write(PAIR + 4, second_value.to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_3, PAIR)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, bytes(cpu.mem_read(NODE_BASE, NODES_SIZE)),
            bytes(cpu.mem_read(PAIR, 8)))

    results = {1: 0, 0: 0}
    for index_case, (previous, following, first, second, seed) in enumerate(cases):
        expected = run(original, START, previous, following, first, second, seed)
        actual = run(candidate, candidate.symbols[NAME], previous, following, first, second, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected[0], "actual": actual[0]})
        results[expected[0]] = results.get(expected[0], 0) + 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8008DFB0: 96 cases with eight fixture nodes, consistent chains with random link mutations (previous links to lower indices only, so the walk terminates), and random pair ends. The return value, the node block and the pair words are compared in full. Return counts: " + json.dumps({str(k): v for k, v in sorted(results.items())}) + ".",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8008dfb0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8008DFB0 whole-routine comparisons; returns {dict(sorted(results.items()))}")


if __name__ == "__main__":
    main()
