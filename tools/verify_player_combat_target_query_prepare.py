"""Verify func_8004AFAC's target-query scalar/vector preparation."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_21, UC_PPC_REG_30,
                               UC_PPC_REG_26, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_FPR30)

NAME = "Func8004AFACTargetQueryPreparePath"
START, END = 0x8004B568, 0x8004B59C
SELF, OWNER, TARGET = 0x81330000, 0x81340000, 0x81410000
CONTEXT, CANDIDATE_SCRATCH, OUTPUTS = 0x81440000, 0x81420000, 0x81430000
REPORT = ROOT / "build/research/player-combat-target-query-prepare-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, scalar_bits, position_bits, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(SELF, bytes(rng.getrandbits(8) for _ in range(0x400)))
    cpu.mem_write(OWNER, bytes(rng.getrandbits(8) for _ in range(0xB400)))
    cpu.mem_write(SELF + 0x64, struct.pack(">I", OWNER))
    cpu.mem_write(OWNER + 0xAFD0, struct.pack(">I", scalar_bits[0]))
    cpu.mem_write(CONTEXT, struct.pack(">I", scalar_bits[1]))
    cpu.mem_write(TARGET, struct.pack(">3I", *position_bits))
    cpu.mem_write(STACK - 0x100, bytes(rng.getrandbits(8) for _ in range(0x200)))
    cpu.mem_write(CANDIDATE_SCRATCH, bytes([0xA5]) * 0x100)
    cpu.mem_write(OUTPUTS, bytes([0x5A]) * 0x20)
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_30, STACK - 0x100 + 0x28)
    cpu.reg_write(UC_PPC_REG_21, CONTEXT + 0x5030)
    cpu.reg_write(UC_PPC_REG_26, TARGET)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def single_bits_from_fpr(value):
    double_value = struct.unpack(">d", struct.pack(">Q", value))[0]
    return struct.unpack(">I", struct.pack(">f", double_value))[0]


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    rng = random.Random(0xB568)
    edges = (0, 0x80000000, 0x3F800000, 0xBF800000, 0x7F800000,
             0xFF800000, 0x7FC00001, 1, 0x7F7FFFFF, 0xFF7FFFFF)
    cases = []
    for index in range(512):
        scalars = (edges[index % len(edges)], edges[(index * 3 + 1) % len(edges)]) if index < 64 else (
            rng.getrandbits(32), rng.getrandbits(32))
        position = tuple(edges[(index + axis * 2) % len(edges)] for axis in range(3)) if index < 64 else tuple(
            rng.getrandbits(32) for _ in range(3))
        cases.append((scalars, position, 0xB568 + index))

    for index, (scalars, position_bits, seed) in enumerate(cases):
        fixture(original, scalars, position_bits, seed)
        fixture(candidate, scalars, position_bits, seed)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=500)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_position = bytes(original.cpu.mem_read(STACK - 0x100 + 0x18, 12))
        expected_scalar = single_bits_from_fpr(original.cpu.reg_read(UC_PPC_REG_FPR30))
        expected_r3 = original.cpu.reg_read(UC_PPC_REG_3)
        expected_r4 = original.cpu.reg_read(UC_PPC_REG_4)
        expected_r4_offset = expected_r4 - (STACK - 0x100)

        candidate.call(NAME, SELF, CONTEXT + 0x5030, TARGET, CANDIDATE_SCRATCH, OUTPUTS)
        actual_position = bytes(candidate.cpu.mem_read(CANDIDATE_SCRATCH + 0x18, 12))
        actual_outputs = bytes(candidate.cpu.mem_read(OUTPUTS, 12))
        actual_scalar = struct.unpack(">I", actual_outputs[:4])[0]
        actual_r3, actual_r4 = struct.unpack(">II", actual_outputs[4:12])
        actual_r4_offset = actual_r4 - CANDIDATE_SCRATCH
        if (expected_position, expected_scalar, expected_r3, expected_r4_offset) != (
                actual_position, actual_scalar, actual_r3, actual_r4_offset):
            raise AssertionError({"case": index,
                                  "scalars": [hex(v) for v in scalars],
                                  "position": [hex(v) for v in position_bits],
                                  "expected": (expected_position.hex(), hex(expected_scalar), hex(expected_r3), hex(expected_r4_offset)),
                                  "actual": (actual_position.hex(), hex(actual_scalar), hex(actual_r3), hex(actual_r4_offset))})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_target_query_prepare.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; checks target-vector stack copy, single-precision scalar sum in live FPR30, and pre-call r3/r4 values. The subsequent func_8004AE64 call is outside this path claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
