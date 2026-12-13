"""Verify carried-weapon versus animation-socket attack-center dispatch."""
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

NAME = "PlayerAttackCarryDispatchContactPath"
START, END = 0x80036C90, 0x80036DB4
ANIM, OWNER, TARGET_REF, TARGET = 0x81300000, 0x81320000, 0x81340000, 0x81350000
GLOBAL, ENV = 0x81500000, 0x81600000
ENV_SIZE = 0x22AC + 50 * 0x1BB0
SDA = 0x802613A0
REPORT = ROOT / "build/research/player-attack-carry-dispatch-path-verification.json"
SOURCES = (
    ROOT / "research/player_attack_carry_dispatch_path.cpp",
    ROOT / "research/player_attack_socket_path.cpp",
    ROOT / "research/player_attack_contact_path.cpp",
)
LINKER_SCRIPT = ROOT / "research/player_attack_carry_dispatch_path.ld"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def f32(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


def fbits(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]


def bits3(values):
    return tuple(struct.unpack(">3I", struct.pack(">3f", *values)))


def reset(cpu):
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def initialize(machine, seed):
    cpu = machine.cpu
    rng = random.Random(seed)
    cpu.mem_write(ANIM, bytes(rng.getrandbits(8) for _ in range(0x1000)))
    cpu.mem_write(ANIM + 0x7D60, bytes(rng.getrandbits(8) for _ in range(0xA0)))
    cpu.mem_write(OWNER, bytes(rng.getrandbits(8) for _ in range(0xB400)))
    cpu.mem_write(TARGET_REF, bytes(rng.getrandbits(8) for _ in range(0x40)))
    cpu.mem_write(TARGET, bytes(rng.getrandbits(8) for _ in range(0xB400)))
    cpu.mem_write(GLOBAL, bytes(rng.getrandbits(8) for _ in range(0x2D900)))
    cpu.mem_write(ENV, bytes(rng.getrandbits(8) for _ in range(ENV_SIZE)))
    cpu.mem_write(0x801A5B44, struct.pack(">I", GLOBAL))
    cpu.mem_write(GLOBAL + 0x2D87C, struct.pack(">I", ENV))
    cpu.mem_write(ANIM + 0x834, struct.pack(">I", OWNER))
    cpu.mem_write(ANIM + 0x848, struct.pack(">I", TARGET_REF))
    cpu.mem_write(TARGET_REF, struct.pack(">I", TARGET))
    reset(cpu)


def fixture(machine, carried_type, object_subtype, socket_side, socket_bits,
            object_position_bits, target_position_bits, target_radius_bits, seed):
    cpu = machine.cpu
    rng = random.Random(seed)
    cpu.mem_write(OWNER + 0x87AE, bytes((carried_type, object_subtype)))
    cpu.mem_write(ANIM + 0x7E05, bytes((socket_side,)))
    cpu.mem_write(ANIM + 0x7D60 + socket_side * 12, struct.pack(">3I", *socket_bits))
    object_address = ENV + 0x22AC + carried_type * 0x1BB0
    cpu.mem_write(object_address + 0x1B6C, struct.pack(">3I", *object_position_bits))
    cpu.mem_write(TARGET + 0xB300, struct.pack(">3I", *target_position_bits))
    cpu.mem_write(TARGET + 0xAFD0, struct.pack(">I", target_radius_bits))
    reset(cpu)


def observe(machine, carried_type):
    cpu = machine.cpu
    slices = (
        (ANIM, 0x1000), (ANIM + 0x7D60, 0xA0),
        (OWNER + 0x8770, 0x50), (OWNER + 0xAFD0, 4),
        (TARGET_REF, 4), (TARGET + 0xAFD0, 0x10),
        (ENV + 0x22AC + carried_type * 0x1BB0, 0x1BB0),
    )
    return tuple(bytes(cpu.mem_read(address, size)) for address, size in slices)


def run_original(machine):
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_31, ANIM)
    cpu.ctl_flush_tb()
    cpu.emu_start(START, END, count=10000)
    pc = cpu.reg_read(UC_PPC_REG_PC)
    if pc != END:
        raise AssertionError(f"original carry-dispatch path stopped at {pc:#x}")
    return cpu.reg_read(UC_PPC_REG_8)


def run_candidate(machine):
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_3, ANIM)
    cpu.emu_start(machine.symbols[NAME], STOP, count=10000)
    pc = cpu.reg_read(UC_PPC_REG_PC)
    if pc != STOP:
        raise AssertionError(f"candidate carry-dispatch path stopped at {pc:#x}")
    return cpu.reg_read(UC_PPC_REG_3)


def run_case(original, candidate, args, seed, case_index):
    for machine in (original, candidate):
        fixture(machine, *args, seed)
    original_result = run_original(original)
    original_memory = observe(original, args[0])
    candidate_result = run_candidate(candidate)
    candidate_memory = observe(candidate, args[0])
    if original_result not in (0, 1) or original_result != candidate_result:
        raise AssertionError({"case": case_index, "original": original_result,
                              "candidate": candidate_result, "inputs": args[:4]})
    if original_memory != candidate_memory:
        raise AssertionError({"case": case_index,
                              "original_attack": original_memory[0][0x8A4:0x8C0].hex(),
                              "candidate_attack": candidate_memory[0][0x8A4:0x8C0].hex(),
                              "original_object": original_memory[6][0x1B6C:0x1B78].hex(),
                              "candidate_object": candidate_memory[6][0x1B6C:0x1B78].hex()})


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_attack_carry_dispatch_path",
                                extra_sources=SOURCES[1:])
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    initialize(original, 0x36C90)
    initialize(candidate, 0x36C90)
    rng = random.Random(0x36C90DB4)
    cases = 0

    # Exhaust every carried subtype value for each in-range environment object
    # index. The actual DOL helper selects weapon versus socket geometry.
    for carried_type in range(50):
        for object_subtype in range(256):
            side = (carried_type + object_subtype) % 10
            socket = tuple(f32(rng.uniform(-50.0, 50.0)) for _ in range(3))
            weapon = tuple(f32(rng.uniform(-200.0, 200.0)) for _ in range(3))
            target = tuple(f32(rng.uniform(-200.0, 200.0)) for _ in range(3))
            target_radius = f32((4.3, 7.2)[(carried_type + object_subtype) & 1])
            args = (carried_type, object_subtype, side, bits3(socket), bits3(weapon),
                    bits3(target), fbits(target_radius))
            run_case(original, candidate, args, 0x36C90000 + cases, cases)
            cases += 1

    # Broaden the valid carried-weapon geometry distribution and exercise exact
    # and neighboring contact thresholds on every environment object slot.
    weapon_radius = struct.unpack(">f", dol.read(0x800F3EDC, 4))[0]
    for index in range(1024):
        carried_type = index % 50
        object_subtype = 2 + (index % 3)
        socket_side = index % 10
        weapon = tuple(f32(rng.uniform(-100.0, 100.0)) for _ in range(3))
        target = tuple(f32(rng.uniform(-150.0, 150.0)) for _ in range(3))
        socket = tuple(f32(rng.uniform(-50.0, 50.0)) for _ in range(3))
        target_radius = f32((4.3, 7.2)[index & 1])
        args = (carried_type, object_subtype, socket_side, bits3(socket), bits3(weapon),
                bits3(target), fbits(target_radius))
        run_case(original, candidate, args, 0x36CA0000 + index, cases)
        cases += 1

    for carried_type in range(50):
        for axis in range(3):
            for offset in (-0.0002, 0.0, 0.0002):
                object_subtype = 2 + (carried_type % 3)
                weapon = (0.0, 0.0, 0.0)
                target = [0.0, 0.0, 0.0]
                target_radius = f32((4.3, 7.2)[carried_type & 1])
                target[axis] = f32(weapon_radius + target_radius + offset)
                args = (carried_type, object_subtype, carried_type % 10,
                        bits3((50.0, -50.0, 25.0)), bits3(weapon), bits3(target),
                        fbits(target_radius))
                run_case(original, candidate, args, 0x36CB0000 + cases, cases)
                cases += 1

    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": cases,
        "original_path": {"start": START, "end": END},
        "candidate_symbol": NAME,
        "source_sha256": {
            "baserom.dol": sha(dol_path),
            **{str(path.relative_to(ROOT)).replace("\\", "/"): sha(path)
               for path in SOURCES},
            "research/player_attack_carry_dispatch_path.ld": sha(LINKER_SCRIPT),
            "tools/verify_player_attack_carry_dispatch_path.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/player_attack_carry_dispatch_path.elf",
        "elf_sha256": sha(elf), "compile_commands": commands,
        "dependencies": {
            "IsCarriedObjWeapon__13CPlayerObject": {
                "address": "0x800457A4", "behavior": "executed unchanged from original DOL"},
            "MATHS_VectorMagnitude__FP5Vec3F": {
                "address": "0x800037C0", "behavior": "executed unchanged from original DOL"},
            "weapon_object_position": "environment+0x22AC+carriedType*0x1BB0+0x1B6C",
            "weapon_attack_radius": "0x800F3EDC (original DOL constant)",
        },
        "scope": f"{cases} pristine-DOL comparisons from 0x{START:08X} through the shared sphere gate at 0x{END:08X}; exhausts all 256 carried-object subtype bytes for each of 50 in-range object IDs, then adds 1,024 randomized valid-weapon cases and 450 boundary neighbors across all object slots. The original weapon predicate and vector-magnitude helper execute unchanged. Compares r8 contact flag, attack state, selected socket/object record, player carry state and target inputs.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
