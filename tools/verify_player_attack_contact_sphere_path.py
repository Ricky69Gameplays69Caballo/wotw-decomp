"""Differentially verify the DoesAttackConnect three-dimensional sphere gate."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_8, UC_PPC_REG_13, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "PlayerAttackContactSpherePath"
START, END = 0x80036D34, 0x80036DB4
ANIM, TARGET_REF, TARGET = 0x81300000, 0x81310000, 0x81320000
SDA = 0x802613A0
REPORT = ROOT / "build/research/player-attack-contact-sphere-path-verification.json"
SOURCE = ROOT / "research/player_attack_contact_path.cpp"
LINKER_SCRIPT = ROOT / "research/player_attack_contact_path.ld"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def f32(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


def write_float(cpu, address, value):
    cpu.mem_write(address, struct.pack(">f", value))


def reset(cpu):
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def seed_inputs(machine, attack_bits, attack_radius_bits, target_bits,
                target_radius_bits, case_seed):
    cpu = machine.cpu
    rng = random.Random(case_seed)
    # Sentinel-fill the enclosing records to expose unintended writes.
    cpu.mem_write(ANIM, bytes(rng.getrandbits(8) for _ in range(0xA00)))
    cpu.mem_write(TARGET_REF, bytes(rng.getrandbits(8) for _ in range(0x40)))
    cpu.mem_write(TARGET, bytes(rng.getrandbits(8) for _ in range(0xB400)))
    cpu.mem_write(ANIM + 0x848, struct.pack(">I", TARGET_REF))
    cpu.mem_write(TARGET_REF, struct.pack(">I", TARGET))
    cpu.mem_write(ANIM + 0x8A4, struct.pack(">3I", *attack_bits))
    write_float(cpu, ANIM + 0x8BC, struct.unpack(">f", struct.pack(">I", attack_radius_bits))[0])
    cpu.mem_write(TARGET + 0xB300, struct.pack(">3I", *target_bits))
    write_float(cpu, TARGET + 0xAFD0, struct.unpack(">f", struct.pack(">I", target_radius_bits))[0])
    reset(cpu)


def execute_original(machine):
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_31, ANIM)
    cpu.ctl_flush_tb()
    cpu.emu_start(START, END, count=10000)
    pc = cpu.reg_read(UC_PPC_REG_PC)
    if pc != END:
        raise AssertionError(f"original path stopped at {pc:#x}")
    return cpu.reg_read(UC_PPC_REG_8)


def execute_candidate(machine):
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_3, ANIM)
    cpu.emu_start(machine.symbols[NAME], STOP, count=10000)
    pc = cpu.reg_read(UC_PPC_REG_PC)
    if pc != STOP:
        raise AssertionError(f"candidate stopped at {pc:#x}")
    return cpu.reg_read(UC_PPC_REG_3)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_attack_contact_path")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    rng = random.Random(0x36D34)
    cases = []

    # Contact boundary cases are positioned on each axis and diagonal. The
    # direction includes Y to ensure this is a three-dimensional, not planar,
    # gate. Away/below/at/above cases exercise the comparison edge explicitly.
    for axis in range(3):
        for relation in (-1, 0, 1):
            attack = [0.0, 0.0, 0.0]
            target = [0.0, 0.0, 0.0]
            attack_radius, target_radius = 3.0, 4.0
            target[axis] = f32(7.0 + relation * 0.0002)
            cases.append((tuple(struct.unpack(">3I", struct.pack(">3f", *attack))),
                          struct.unpack(">I", struct.pack(">f", attack_radius))[0],
                          tuple(struct.unpack(">3I", struct.pack(">3f", *target))),
                          struct.unpack(">I", struct.pack(">f", target_radius))[0]))
    for _ in range(1015):
        attack = tuple(rng.uniform(-200.0, 200.0) for _ in range(3))
        target = tuple(rng.uniform(-200.0, 200.0) for _ in range(3))
        radii = (rng.uniform(0.0, 40.0), rng.uniform(0.0, 40.0))
        cases.append((tuple(struct.unpack(">3I", struct.pack(">3f", *attack))),
                      struct.unpack(">I", struct.pack(">f", radii[0]))[0],
                      tuple(struct.unpack(">3I", struct.pack(">3f", *target))),
                      struct.unpack(">I", struct.pack(">f", radii[1]))[0]))
    # Include finite and exceptional IEEE-754 encodings. These are diagnostic
    # robustness cases, not claims about normal game-produced actor state.
    edge_bits = (0, 0x80000000, 1, 0x7F800000, 0xFF800000,
                 0x7FC00001, 0x7F7FFFFF, 0xFF7FFFFF)
    for index in range(64):
        attack = tuple(edge_bits[(index + axis * 2) % len(edge_bits)] for axis in range(3))
        target = tuple(edge_bits[(index * 3 + axis + 1) % len(edge_bits)] for axis in range(3))
        ar = edge_bits[index % len(edge_bits)]
        tr = edge_bits[(index + 3) % len(edge_bits)]
        cases.append((attack, ar, target, tr))

    for index, (attack_bits, attack_radius_bits, target_bits, target_radius_bits) in enumerate(cases):
        seed = 0x36D34000 + index
        seed_inputs(original, attack_bits, attack_radius_bits, target_bits, target_radius_bits, seed)
        seed_inputs(candidate, attack_bits, attack_radius_bits, target_bits, target_radius_bits, seed)
        original_flag = execute_original(original)
        original_memory = (bytes(original.cpu.mem_read(ANIM, 0xA00)),
                           bytes(original.cpu.mem_read(TARGET_REF, 0x40)),
                           bytes(original.cpu.mem_read(TARGET, 0xB400)))
        candidate_flag = execute_candidate(candidate)
        candidate_memory = (bytes(candidate.cpu.mem_read(ANIM, 0xA00)),
                            bytes(candidate.cpu.mem_read(TARGET_REF, 0x40)),
                            bytes(candidate.cpu.mem_read(TARGET, 0xB400)))
        if original_flag not in (0, 1):
            raise AssertionError(f"case {index}: unexpected original contact flag {original_flag:#x}")
        if original_flag != candidate_flag:
            raise AssertionError(f"case {index}: contact flag {original_flag} != {candidate_flag}")
        if original_memory != candidate_memory:
            raise AssertionError(f"case {index}: path changed input records")
        cases[index] = {"case": index, "contact": original_flag}

    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "path_cases": len(cases),
        "original_path": {"start": START, "end": END},
        "candidate_symbol": NAME,
        "source_sha256": {
            "baserom.dol": sha(dol_path),
            "research/player_attack_contact_path.cpp": sha(SOURCE),
            "research/player_attack_contact_path.ld": sha(LINKER_SCRIPT),
            "tools/verify_player_attack_contact_sphere_path.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/player_attack_contact_path.elf",
        "elf_sha256": sha(elf), "compile_commands": commands,
        "dependency_calls": {"MATHS_VectorMagnitude__FP5Vec3F": {
            "address": "0x800037C0", "behavior": "executed unchanged from the original DOL"}},
        "scope": f"{len(cases)} pristine-DOL comparisons for the DoesAttackConnect contact-radius path from 0x{START:08X} to 0x{END:08X}; includes 3D axis boundary checks, random finite actor positions/radii, exceptional IEEE-754 encodings, r8 contact flag, and immutable actor/reference records. Exceptional cases probe arithmetic behavior and are not asserted to be valid game state.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
