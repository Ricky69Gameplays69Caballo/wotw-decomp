"""Verify func_8004AFAC's target-vector subtraction and magnitude store."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
                               UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
                               UC_PPC_REG_6, UC_PPC_REG_24, UC_PPC_REG_26,
                               UC_PPC_REG_27, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_13)

NAME = "Func8004AFACTargetDistancePath"
START, END = 0x8004B448, 0x8004B488
SELF, OWNER_POS, TARGET_POS, SCRATCH = (0x81330000, 0x81400000,
                                         0x81410000, 0x81420000)
SDA, SDA2 = 0x802613A0, 0x802713A0
REPORT = ROOT / "build/research/player-combat-target-distance-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup_common(cpu):
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_2, SDA2)
    cpu.reg_write(UC_PPC_REG_13, SDA)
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
    rng = random.Random(0xB448)
    edges = (0x00000000, 0x80000000, 0x3F800000, 0xBF800000,
             0x7F800000, 0xFF800000, 0x7FC00001, 0x00000001,
             0x7F7FFFFF, 0xFF7FFFFF)
    cases = []
    for index in range(512):
        if index < 80:
            owner = tuple(edges[(index + axis) % len(edges)] for axis in range(3))
            target = tuple(edges[(index * 3 + axis + 1) % len(edges)] for axis in range(3))
        else:
            owner = tuple(rng.getrandbits(32) for _ in range(3))
            target = tuple(rng.getrandbits(32) for _ in range(3))
        cases.append((owner, target, 0xB448 + index))

    for index, (owner_bits, target_bits, seed) in enumerate(cases):
        local_rng = random.Random(seed)
        self_bytes = bytes(local_rng.getrandbits(8) for _ in range(0x400))
        stack_bytes = bytes(local_rng.getrandbits(8) for _ in range(0x200))
        for machine in (original, candidate):
            cpu = machine.cpu
            cpu.mem_write(SELF, self_bytes)
            cpu.mem_write(OWNER_POS, struct.pack(">3I", *owner_bits))
            cpu.mem_write(TARGET_POS, struct.pack(">3I", *target_bits))
            cpu.mem_write(SCRATCH, bytes([0xA5]) * 0x40)
            cpu.mem_write(STACK - 0x100, stack_bytes)
            setup_common(cpu)

        original.cpu.reg_write(UC_PPC_REG_24, STACK - 0x100 + 0x48)
        original.cpu.reg_write(UC_PPC_REG_26, TARGET_POS)
        original.cpu.reg_write(UC_PPC_REG_27, OWNER_POS)
        original.cpu.reg_write(UC_PPC_REG_31, SELF)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=1000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_scratch = bytes(original.cpu.mem_read(STACK - 0x100 + 0x48, 0x40))
        expected_owner = bytes(original.cpu.mem_read(OWNER_POS, 0x40))
        expected_target = bytes(original.cpu.mem_read(TARGET_POS, 0x40))

        cpu = candidate.cpu
        for register, value in ((UC_PPC_REG_3, SELF), (UC_PPC_REG_4, OWNER_POS),
                                (UC_PPC_REG_5, TARGET_POS), (UC_PPC_REG_6, SCRATCH)):
            cpu.reg_write(register, value)
        cpu.emu_start(candidate.symbols[NAME], STOP, count=1000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"candidate_case": index, "pc": hex(cpu.reg_read(UC_PPC_REG_PC))})
        actual_self = bytes(cpu.mem_read(SELF, 0x400))
        actual_scratch = bytes(cpu.mem_read(SCRATCH, 0x40))
        actual_owner = bytes(cpu.mem_read(OWNER_POS, 0x40))
        actual_target = bytes(cpu.mem_read(TARGET_POS, 0x40))
        if (expected_self, expected_scratch[:12], expected_owner, expected_target) != (
                actual_self, actual_scratch[:12], actual_owner, actual_target):
            raise AssertionError({"case": index,
                                  "owner_bits": [hex(v) for v in owner_bits],
                                  "target_bits": [hex(v) for v in target_bits],
                                  "distance": (expected_self[0x8C:0x90].hex(), actual_self[0x8C:0x90].hex()),
                                  "scratch": (expected_scratch[:12].hex(), actual_scratch[:12].hex())})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_target_distance.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "dependency_calls": {"MATHS_VectorMagnitude__FP5Vec3F": {
            "address": "0x800037C0", "behavior": "executed the original DOL implementation unchanged"}},
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; compares the full instance, scratch vector and input vectors. Covers signed zeros, subnormals, infinities, quiet NaNs and randomized IEEE-754 bit patterns. The original vector-magnitude helper remains an unchanged dependency.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
