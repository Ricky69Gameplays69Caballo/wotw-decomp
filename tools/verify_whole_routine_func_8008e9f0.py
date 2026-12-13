"""Differentially verify the whole original routine func_8008E9F0 (list validation with per-node checks) against the pristine DOL.

The routine makes no calls. Eight fixture nodes at 0x81130100 + k * 0x300 carry previous links at +0x2E0 and next links at +0x2E4, a halfword
at +0x2C8 (4 in about 85% of nodes) and a signed word at +0x2D0 (small random values, sorted in about half the cases so both sides of the
non-decreasing check occur). Previous links only point to lower-indexed nodes, so the backward walk is finite. The pair at 0x81131A00 has
first and second words chosen from the nodes or zero, and random words at +8 and +0xC. The return value, the nodes and the pair are compared
in full after each run.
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

NAME = "func_8008E9F0"
START = 0x8008E9F0
NODE_BASE, NODE_STRIDE, NODE_COUNT = 0x81130100, 0x300, 8
NODES_SIZE = NODE_STRIDE * NODE_COUNT
PAIR = 0x81131A00
REPORT = ROOT / "build/research/whole-routine-func-8008e9f0-verification.json"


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

    rng = random.Random(0x8008E9F0)
    cases = []
    for _ in range(96):
        length = rng.randrange(0, NODE_COUNT + 1)
        order = rng.sample(range(NODE_COUNT), length)
        previous = [None] * NODE_COUNT
        following = [None] * NODE_COUNT
        for position, index in enumerate(order):
            previous[index] = order[position - 1] if position > 0 else None
            following[index] = order[position + 1] if position + 1 < length else None
        for index in range(NODE_COUNT):
            if rng.random() < 0.02:
                lower = list(range(index))
                previous[index] = rng.choice([None] + lower) if lower else None
            if rng.random() < 0.02:
                following[index] = rng.choice([None] + list(range(NODE_COUNT)))
        flags = [4 if rng.random() < 0.97 else rng.choice([0, 3, 5]) for _ in range(NODE_COUNT)]
        values = [rng.randrange(-2, 4) for _ in range(NODE_COUNT)]
        if rng.random() < 0.7:
            # Non-decreasing along the backward walk from the last node: values fall as the list position rises.
            for position, index in enumerate(order):
                values[index] = len(order) - position
        def pick_end():
            choice = rng.random()
            if choice < 0.2 or not order:
                return None
            if choice < 0.7:
                return order[-1] if rng.random() < 0.6 else order[0]
            return rng.randrange(NODE_COUNT)
        first = pick_end()
        second = None if (rng.random() < 0.7 or not order) else order[0]
        pair_tail = (rng.choice([0, 1, -1, 5]) & 0xFFFFFFFF, rng.choice([0, 0, 1, 2, -3, rng.getrandbits(32)]) & 0xFFFFFFFF)
        cases.append((previous, following, flags, values, first, second, pair_tail, rng.getrandbits(32)))

    def run(machine, start, previous, following, flags, values, first, second, pair_tail, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        block = bytearray(local.getrandbits(8) for _ in range(NODES_SIZE))
        for index in range(NODE_COUNT):
            base = index * NODE_STRIDE
            block[base + 0x2E0:base + 0x2E4] = (0 if previous[index] is None else node(previous[index])).to_bytes(4, "big")
            block[base + 0x2E4:base + 0x2E8] = (0 if following[index] is None else node(following[index])).to_bytes(4, "big")
            block[base + 0x2C8:base + 0x2CA] = flags[index].to_bytes(2, "big")
            block[base + 0x2D0:base + 0x2D4] = (values[index] & 0xFFFFFFFF).to_bytes(4, "big")
        cpu.mem_write(NODE_BASE, bytes(block))
        pair = bytearray(0x10)
        pair[0:4] = (0 if first is None else node(first)).to_bytes(4, "big")
        pair[4:8] = (0 if second is None else node(second)).to_bytes(4, "big")
        pair[8:12] = pair_tail[0].to_bytes(4, "big")
        pair[12:16] = pair_tail[1].to_bytes(4, "big")
        cpu.mem_write(PAIR, bytes(pair))
        cpu.reg_write(UC_PPC_REG_3, PAIR)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, bytes(cpu.mem_read(NODE_BASE, NODES_SIZE)),
            bytes(cpu.mem_read(PAIR, 0x10)))

    results = {0: 0, 1: 0}
    for index_case, (previous, following, flags, values, first, second, pair_tail, seed) in enumerate(cases):
        args = (previous, following, flags, values, first, second, pair_tail, seed)
        expected = run(original, START, *args)
        actual = run(candidate, candidate.symbols[NAME], *args)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected[0], "actual": actual[0]})
        results[expected[0]] = results.get(expected[0], 0) + 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8008E9F0: 96 cases with eight nodes whose links are consistent (about 10% of links mutated, previous links only to lower indices), halfwords at +0x2C8 that are 4 in about 85% of nodes, signed words at +0x2D0 sorted in about half the cases, a random pair with first and second words from the nodes or zero, and random tail words. The routine makes no calls. The return value, the node block and the pair are compared in full. Return counts: " + json.dumps({str(k): v for k, v in sorted(results.items())}) + ".",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8008e9f0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8008E9F0 whole-routine comparisons; returns {dict(sorted(results.items()))}")


if __name__ == "__main__":
    main()
