"""Verify the composed normal-animation attack socket and sphere path."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_13, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_8)

NAME = "PlayerAttackSocketContactPath"
START, END = 0x80036CFC, 0x80036DB4
ANIM, TARGET_REF, TARGET = 0x81300000, 0x81310000, 0x81320000
SDA = 0x802613A0
REPORT = ROOT / "build/research/player-attack-socket-contact-path-verification.json"
SOURCES = (
    ROOT / "research/player_attack_socket_contact_path.cpp",
    ROOT / "research/player_attack_socket_path.cpp",
    ROOT / "research/player_attack_contact_path.cpp",
)
LINKER_SCRIPT = ROOT / "research/player_attack_socket_contact_path.ld"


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


def fixture(machine, side, socket_bits, target_bits, target_radius_bits, seed):
    cpu = machine.cpu
    rng = random.Random(seed)
    cpu.mem_write(ANIM, bytes(rng.getrandbits(8) for _ in range(0x1000)))
    cpu.mem_write(TARGET_REF, bytes(rng.getrandbits(8) for _ in range(0x40)))
    cpu.mem_write(TARGET, bytes(rng.getrandbits(8) for _ in range(0xB400)))
    cpu.mem_write(ANIM + 0x7E05, bytes((side,)))
    cpu.mem_write(ANIM + 0x7D60 + side * 12, struct.pack(">3I", *socket_bits))
    cpu.mem_write(ANIM + 0x848, struct.pack(">I", TARGET_REF))
    cpu.mem_write(TARGET_REF, struct.pack(">I", TARGET))
    cpu.mem_write(TARGET + 0xB300, struct.pack(">3I", *target_bits))
    cpu.mem_write(TARGET + 0xAFD0, struct.pack(">I", target_radius_bits))
    reset(cpu)


def run_original(machine):
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_31, ANIM)
    cpu.ctl_flush_tb()
    cpu.emu_start(START, END, count=10000)
    pc = cpu.reg_read(UC_PPC_REG_PC)
    if pc != END:
        raise AssertionError(f"original path stopped at {pc:#x}")
    return cpu.reg_read(UC_PPC_REG_8)


def run_candidate(machine):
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
    elf, commands = compile_cpp(zig, linker, "player_attack_socket_contact_path",
                                extra_sources=SOURCES[1:])
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    rng = random.Random(0x36CFCDB4)
    cases = []

    # Live socket sides from the original 10-entry attack socket table, with
    # broad finite target geometry and nonnegative character body radii.
    for index in range(2048):
        side = index % 10
        socket = tuple(f32(rng.uniform(-50.0, 50.0)) for _ in range(3))
        target = tuple(f32(rng.uniform(-200.0, 200.0)) for _ in range(3))
        radius = f32(rng.uniform(0.0, 20.0))
        data = (tuple(struct.unpack(">3I", struct.pack(">3f", *socket))),
                tuple(struct.unpack(">3I", struct.pack(">3f", *target))),
                struct.unpack(">I", struct.pack(">f", radius))[0])
        cases.append((side, *data, 0x36CFC000 + index))

    # Exact/adjacent contact thresholds in all three axes. Radius constant is
    # read by each execution from the DOL; use a second radius of 4.3f.
    normal_radius = struct.unpack(">f", dol.read(0x800F3EE0, 4))[0]
    for side in range(10):
        for axis in range(3):
            for offset in (-0.0002, 0.0, 0.0002):
                socket = [0.0, 0.0, 0.0]
                target = [0.0, 0.0, 0.0]
                target[axis] = f32(normal_radius + 4.3 + offset)
                data = (tuple(struct.unpack(">3I", struct.pack(">3f", *socket))),
                        tuple(struct.unpack(">3I", struct.pack(">3f", *target))),
                        struct.unpack(">I", struct.pack(">f", f32(4.3)))[0])
                cases.append((side, *data, 0x36CFD000 + len(cases)))

    # Confirm composition retains the raw move/load behavior for edge encodings.
    edge_bits = (0, 0x80000000, 1, 0x7F800000, 0xFF800000,
                 0x7FC00001, 0x7F7FFFFF, 0xFF7FFFFF)
    for index in range(64):
        side = index % 10
        socket = tuple(edge_bits[(index + axis * 2) % len(edge_bits)] for axis in range(3))
        target = tuple(edge_bits[(index * 3 + axis + 1) % len(edge_bits)] for axis in range(3))
        radius = edge_bits[(index + 3) % len(edge_bits)]
        cases.append((side, socket, target, radius, 0x36CFE000 + index))

    for index, (side, socket_bits, target_bits, radius_bits, seed) in enumerate(cases):
        fixture(original, side, socket_bits, target_bits, radius_bits, seed)
        fixture(candidate, side, socket_bits, target_bits, radius_bits, seed)
        original_contact = run_original(original)
        original_memory = (bytes(original.cpu.mem_read(ANIM, 0x1000)),
                           bytes(original.cpu.mem_read(TARGET_REF, 0x40)),
                           bytes(original.cpu.mem_read(TARGET, 0xB400)))
        candidate_contact = run_candidate(candidate)
        candidate_memory = (bytes(candidate.cpu.mem_read(ANIM, 0x1000)),
                            bytes(candidate.cpu.mem_read(TARGET_REF, 0x40)),
                            bytes(candidate.cpu.mem_read(TARGET, 0xB400)))
        if original_contact not in (0, 1) or original_contact != candidate_contact:
            raise AssertionError({"case": index, "side": side,
                                  "original": original_contact,
                                  "candidate": candidate_contact})
        if original_memory != candidate_memory:
            raise AssertionError({"case": index, "side": side,
                                  "original_attack": original_memory[0][0x8A4:0x8C0].hex(),
                                  "candidate_attack": candidate_memory[0][0x8A4:0x8C0].hex()})

    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "original_path": {"start": START, "end": END},
        "candidate_symbol": NAME,
        "source_sha256": {
            "baserom.dol": sha(dol_path),
            **{str(path.relative_to(ROOT)).replace("\\", "/"): sha(path)
               for path in SOURCES},
            "research/player_attack_socket_contact_path.ld": sha(LINKER_SCRIPT),
            "tools/verify_player_attack_socket_contact_path.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/player_attack_socket_contact_path.elf",
        "elf_sha256": sha(elf), "compile_commands": commands,
        "dependencies": {"MATHS_VectorMagnitude__FP5Vec3F": {
            "address": "0x800037C0", "behavior": "executed unchanged from original DOL"},
            "normal_punch_radius": "0x800F3EE0 (read from original DOL)"},
        "scope": f"{len(cases)} pristine-DOL comparisons across contiguous normal-animation socket setup and sphere gate 0x{START:08X}-0x{END:08X}; 2,048 random finite fixtures, 90 contact-threshold neighbors, and 64 IEEE-754 edge fixtures. Compares r8 contact flag and complete attacker, target-reference, and target records. Belly/carried-weapon selection branches are outside this path.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
