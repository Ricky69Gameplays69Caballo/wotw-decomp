"""Differentially verify the whole original routine func_8008971C (address-sorted free-block insertion with coalescing) against the pristine DOL.

The routine makes no calls. Twelve 0x40-byte slots hold blocks with previous link at +0, next link at +4 and size at +8. Each case
builds an address-sorted list over a random subset of the first eight slots (so next links always increase and the walk is finite),
inserts a block from a free slot, and uses sizes of 0x10, 0x20, 0x40 and 0x80 so that adjacency (and therefore both merge paths)
happens often. The return value and the whole 0x300-byte slot region are compared in full after each run.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8008971C"
START = 0x8008971C
SLOT_BASE, SLOT_STRIDE, SLOT_COUNT = 0x81130100, 0x40, 12
REGION_SIZE = SLOT_STRIDE * SLOT_COUNT
REPORT = ROOT / "build/research/whole-routine-func-8008971c-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def slot(index):
    return SLOT_BASE + index * SLOT_STRIDE


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0x8971C)
    cases = []
    for _ in range(96):
        members = sorted(rng.sample(range(8), rng.randrange(0, 9)))
        free = [i for i in range(SLOT_COUNT) if i not in members]
        block = rng.choice(free)
        sizes = {i: rng.choice([0x10, 0x20, 0x40, 0x40, 0x80]) for i in range(SLOT_COUNT)}
        cases.append((members, block, sizes, rng.getrandbits(32)))

    def run(machine, start, members, block, sizes, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        region = bytearray(local.getrandbits(8) for _ in range(REGION_SIZE))
        cpu.mem_write(SLOT_BASE, bytes(region))
        for position, index in enumerate(members):
            previous_link = slot(members[position - 1]) if position > 0 else 0
            next_link = slot(members[position + 1]) if position + 1 < len(members) else 0
            cpu.mem_write(slot(index), previous_link.to_bytes(4, "big"))
            cpu.mem_write(slot(index) + 4, next_link.to_bytes(4, "big"))
            cpu.mem_write(slot(index) + 8, sizes[index].to_bytes(4, "big"))
        head = slot(members[0]) if members else 0
        cpu.mem_write(slot(block) + 8, sizes[block].to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_3, head)
        cpu.reg_write(UC_PPC_REG_4, slot(block))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, bytes(cpu.mem_read(SLOT_BASE, REGION_SIZE)))

    outcomes = {"block_first": 0, "head_kept": 0}
    for index_case, (members, block, sizes, seed) in enumerate(cases):
        expected = run(original, START, members, block, sizes, seed)
        actual = run(candidate, candidate.symbols[NAME], members, block, sizes, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "members": members, "block": block,
                "expected": hex(expected[0]), "actual": hex(actual[0])})
        if expected[0] == slot(block):
            outcomes["block_first"] += 1
        else:
            outcomes["head_kept"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8008971C: 96 cases with random address-sorted lists of up to eight blocks, a random free block inserted, and sizes of 0x10 to 0x80 so that both merge paths occur. The routine makes no calls. The return value and the whole 0x300-byte slot region are compared in full. Outcomes: " + json.dumps(outcomes) + ".",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8008971c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8008971C whole-routine comparisons; outcomes {outcomes}")


if __name__ == "__main__":
    main()
