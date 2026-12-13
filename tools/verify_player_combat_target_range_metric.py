"""Verify func_8004AFAC's target-range magnitude calculation."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
                               UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13,
                               UC_PPC_REG_24, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "Func8004AFACTargetRangeMetricPath"
START, END = 0x8004B4CC, 0x8004B4E4
SELF, VECTOR = 0x81330000, 0x81400000
SDA, SDA2 = 0x802613A0, 0x802713A0
REPORT = ROOT / "build/research/player-combat-target-range-metric-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, vector_bits, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(SELF, bytes(rng.getrandbits(8) for _ in range(0x400)))
    cpu.mem_write(VECTOR, struct.pack(">3I", *vector_bits) + bytes([0xA5]) * 0x34)
    cpu.mem_write(STACK - 0x100, bytes(rng.getrandbits(8) for _ in range(0x200)))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_2, SDA2)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_24, VECTOR)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    rng = random.Random(0xB4CC)
    edges = (0, 0x80000000, 0x3F800000, 0xBF800000, 0x7F800000,
             0xFF800000, 0x7FC00001, 1, 0x7F7FFFFF, 0xFF7FFFFF)
    cases = []
    for index in range(512):
        vector = tuple(edges[(index + axis * 3) % len(edges)] for axis in range(3)) if index < 64 else tuple(
            rng.getrandbits(32) for _ in range(3))
        cases.append((vector, 0xB4CC + index))

    for index, (vector_bits, seed) in enumerate(cases):
        setup(original, vector_bits, seed)
        setup(candidate, vector_bits, seed)
        original_vector = STACK - 0x100 + 0x48
        original.cpu.mem_write(original_vector, struct.pack(">3I", *vector_bits) + bytes([0xA5]) * 0x34)
        original.cpu.reg_write(UC_PPC_REG_24, original_vector)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=1000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_vector = bytes(original.cpu.mem_read(original_vector, 0x40))

        cpu = candidate.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_2, SDA2)
        cpu.reg_write(UC_PPC_REG_13, SDA)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.reg_write(UC_PPC_REG_3, SELF)
        cpu.reg_write(UC_PPC_REG_4, VECTOR)
        cpu.emu_start(candidate.symbols[NAME], STOP, count=1000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"candidate_case": index, "pc": hex(cpu.reg_read(UC_PPC_REG_PC))})
        actual_self = bytes(cpu.mem_read(SELF, 0x400))
        actual_vector = bytes(cpu.mem_read(VECTOR, 0x40))
        if (expected_self, expected_vector) != (actual_self, actual_vector):
            raise AssertionError({"case": index, "input": [hex(v) for v in vector_bits],
                                  "distance": (expected_self[0x94:0x98].hex(), actual_self[0x94:0x98].hex()),
                                  "vector": (expected_vector[:12].hex(), actual_vector[:12].hex())})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_target_range_metric.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "dependency_calls": {"MATHS_VectorMagnitude__FP5Vec3F": {
            "address": "0x800037C0", "behavior": "executed unchanged from the original DOL"}},
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; compares the full instance and vector buffer, including the in-place constant overwrite. Covers edge and randomized IEEE-754 vector bits; original magnitude helper remains unchanged.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
