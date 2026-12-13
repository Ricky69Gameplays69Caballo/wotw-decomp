"""Verify the composed belly-attack sphere setup and contact path."""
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

NAME = "PlayerAttackBellyContactPath"
START, END = 0x80036C58, 0x80036DB4
ANIM, OWNER_CENTER, OWNER, TARGET_REF, TARGET = (
    0x81300000, 0x81310000, 0x81320000, 0x81330000, 0x81340000)
SDA = 0x802613A0
REPORT = ROOT / "build/research/player-attack-belly-contact-path-verification.json"
SOURCES = (
    ROOT / "research/player_attack_belly_path.cpp",
    ROOT / "research/player_attack_contact_path.cpp",
)
LINKER_SCRIPT = ROOT / "research/player_attack_belly_path.ld"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def f32(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


def reset(cpu):
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def fixture(machine, center_bits, body_radius_bits, target_bits,
            target_radius_bits, seed):
    cpu = machine.cpu
    rng = random.Random(seed)
    cpu.mem_write(ANIM, bytes(rng.getrandbits(8) for _ in range(0x1000)))
    cpu.mem_write(OWNER_CENTER, struct.pack(">3I", *center_bits))
    cpu.mem_write(OWNER, bytes(rng.getrandbits(8) for _ in range(0xB400)))
    cpu.mem_write(TARGET_REF, bytes(rng.getrandbits(8) for _ in range(0x40)))
    cpu.mem_write(TARGET, bytes(rng.getrandbits(8) for _ in range(0xB400)))
    cpu.mem_write(ANIM + 0x834, struct.pack(">I", OWNER))
    cpu.mem_write(ANIM + 0x848, struct.pack(">I", TARGET_REF))
    cpu.mem_write(ANIM + 0x89C, struct.pack(">I", OWNER_CENTER))
    cpu.mem_write(TARGET_REF, struct.pack(">I", TARGET))
    cpu.mem_write(OWNER + 0xAFD0, struct.pack(">I", body_radius_bits))
    cpu.mem_write(TARGET + 0xB300, struct.pack(">3I", *target_bits))
    cpu.mem_write(TARGET + 0xAFD0, struct.pack(">I", target_radius_bits))
    reset(cpu)


def run_original(machine):
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_31, ANIM)
    cpu.reg_write(UC_PPC_REG_8, OWNER_CENTER)
    cpu.ctl_flush_tb()
    cpu.emu_start(START, END, count=10000)
    pc = cpu.reg_read(UC_PPC_REG_PC)
    if pc != END:
        raise AssertionError(f"original belly-contact path stopped at {pc:#x}")
    return cpu.reg_read(UC_PPC_REG_8)


def run_candidate(machine):
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_3, ANIM)
    cpu.emu_start(machine.symbols[NAME], STOP, count=10000)
    pc = cpu.reg_read(UC_PPC_REG_PC)
    if pc != STOP:
        raise AssertionError(f"candidate belly-contact path stopped at {pc:#x}")
    return cpu.reg_read(UC_PPC_REG_3)


def bits3(values):
    return tuple(struct.unpack(">3I", struct.pack(">3f", *values)))


def fbits(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_attack_belly_path",
                                extra_sources=SOURCES[1:])
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    rng = random.Random(0x36C58DB4)
    cases = []

    # Live Tom/Jerry body radii and random body/target coordinates.
    body_radii = (f32(7.2), f32(4.3))
    target_radii = (f32(7.2), f32(4.3))
    for index in range(2048):
        center = tuple(f32(rng.uniform(-100.0, 100.0)) for _ in range(3))
        target = tuple(f32(rng.uniform(-200.0, 200.0)) for _ in range(3))
        body_radius = body_radii[index % 2]
        target_radius = target_radii[(index // 2) % 2]
        cases.append((bits3(center), fbits(body_radius), bits3(target),
                      fbits(target_radius), 0x36C58000 + index))

    extension = struct.unpack(">f", dol.read(0x800F3ED8, 4))[0]
    for body_radius in body_radii:
        attack_radius = f32(body_radius + extension)
        for target_radius in target_radii:
            combined = f32(attack_radius + target_radius)
            for axis in range(3):
                for offset in (-0.0002, 0.0, 0.0002):
                    center = (0.0, 0.0, 0.0)
                    target = [0.0, 0.0, 0.0]
                    target[axis] = f32(combined + offset)
                    cases.append((bits3(center), fbits(body_radius), bits3(target),
                                  fbits(target_radius), 0x36C59000 + len(cases)))

    edge_bits = (0, 0x80000000, 1, 0x7F800000, 0xFF800000,
                 0x7FC00001, 0x7F7FFFFF, 0xFF7FFFFF)
    for index in range(64):
        center = tuple(edge_bits[(index + axis * 2) % len(edge_bits)] for axis in range(3))
        target = tuple(edge_bits[(index * 3 + axis + 1) % len(edge_bits)] for axis in range(3))
        body_radius = fbits(body_radii[index % 2])
        target_radius = edge_bits[(index + 3) % len(edge_bits)]
        cases.append((center, body_radius, target, target_radius, 0x36C5E000 + index))

    for index, (center, body_radius, target, target_radius, seed) in enumerate(cases):
        fixture(original, center, body_radius, target, target_radius, seed)
        fixture(candidate, center, body_radius, target, target_radius, seed)
        result_original = run_original(original)
        memory_original = tuple(bytes(original.cpu.mem_read(address, size)) for address, size in (
            (ANIM, 0x1000), (OWNER_CENTER, 0x40), (OWNER, 0xB400),
            (TARGET_REF, 0x40), (TARGET, 0xB400)))
        result_candidate = run_candidate(candidate)
        memory_candidate = tuple(bytes(candidate.cpu.mem_read(address, size)) for address, size in (
            (ANIM, 0x1000), (OWNER_CENTER, 0x40), (OWNER, 0xB400),
            (TARGET_REF, 0x40), (TARGET, 0xB400)))
        if result_original not in (0, 1) or result_original != result_candidate:
            raise AssertionError({"case": index, "original": result_original,
                                  "candidate": result_candidate})
        if memory_original != memory_candidate:
            raise AssertionError({"case": index,
                                  "original_attack": memory_original[0][0x8A4:0x8C0].hex(),
                                  "candidate_attack": memory_candidate[0][0x8A4:0x8C0].hex()})

    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "original_path": {"start": START, "end": END},
        "candidate_symbol": NAME,
        "source_sha256": {
            "baserom.dol": sha(dol_path),
            **{str(path.relative_to(ROOT)).replace("\\", "/"): sha(path)
               for path in SOURCES},
            "research/player_attack_belly_path.ld": sha(LINKER_SCRIPT),
            "tools/verify_player_attack_belly_path.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/player_attack_belly_path.elf",
        "elf_sha256": sha(elf), "compile_commands": commands,
        "data_dependencies": {
            "belly_radius_extension": "0x800F3ED8 (original DOL constant)",
            "body_radius": "owner+0xAFD0",
            "body_center_pointer": "animation+0x89C",
        },
        "dependency_calls": {"MATHS_VectorMagnitude__FP5Vec3F": {
            "address": "0x800037C0", "behavior": "executed unchanged from original DOL"}},
        "scope": f"{len(cases)} pristine-DOL comparisons from belly attack setup at 0x{START:08X} through the shared sphere gate at 0x{END:08X}; 2,048 random finite fixtures using Tom/Jerry body radii, 36 contact-boundary neighbors, and 64 IEEE-754 probes. Compares contact flag and complete attacker, owner, and target memory. Carried-weapon and non-belly animation branches are outside this path.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
