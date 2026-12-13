"""Verify the animation-socket attack-center/radius setup branch."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_13, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "PlayerAttackAnimationSocketSetupPath"
START, END = 0x80036CFC, 0x80036D34
ANIM, SDA = 0x81300000, 0x802613A0
REPORT = ROOT / "build/research/player-attack-socket-setup-path-verification.json"
SOURCE = ROOT / "research/player_attack_socket_path.cpp"
LINKER_SCRIPT = ROOT / "research/player_attack_socket_path.ld"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reset(cpu):
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def setup(machine, side, seed):
    cpu = machine.cpu
    rng = random.Random(seed)
    cpu.mem_write(ANIM, bytes(rng.getrandbits(8) for _ in range(0x1000)))
    cpu.mem_write(ANIM + 0x7E05, bytes((side,)))
    reset(cpu)


def run_original(machine):
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_31, ANIM)
    cpu.ctl_flush_tb()
    cpu.emu_start(START, END, count=100)
    pc = cpu.reg_read(UC_PPC_REG_PC)
    if pc != END:
        raise AssertionError(f"original path stopped at {pc:#x}")
    return bytes(cpu.mem_read(ANIM, 0x1000))


def run_candidate(machine):
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_3, ANIM)
    cpu.emu_start(machine.symbols[NAME], STOP, count=100)
    pc = cpu.reg_read(UC_PPC_REG_PC)
    if pc != STOP:
        raise AssertionError(f"candidate stopped at {pc:#x}")
    return bytes(cpu.mem_read(ANIM, 0x1000))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_attack_socket_path")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    rng = random.Random(0x36CFC)
    cases = []

    # Exercise all byte-valued side indices twice. This covers the ten
    # documented live sockets and verifies the table addressing for every
    # representable selector value within the mapped player record.
    for side in range(256):
        for repeat in range(2):
            seed = 0x36CFC00 + side * 2 + repeat
            setup(original, side, seed)
            setup(candidate, side, seed)
            expected = run_original(original)
            actual = run_candidate(candidate)
            if expected != actual:
                raise AssertionError({"side": side, "repeat": repeat,
                                      "attack_center_original": expected[0x8A4:0x8B0].hex(),
                                      "attack_center_candidate": actual[0x8A4:0x8B0].hex(),
                                      "radius_original": expected[0x8BC:0x8C0].hex(),
                                      "radius_candidate": actual[0x8BC:0x8C0].hex()})
            cases.append({"side": side, "repeat": repeat})

    # Add socket-index-specific IEEE-754 encodings, including signed zero,
    # subnormal, infinities and quiet NaN. These are arithmetic fidelity probes.
    edges = (0, 0x80000000, 1, 0x7F800000, 0xFF800000,
             0x7FC00001, 0x7F7FFFFF, 0xFF7FFFFF)
    for index in range(64):
        side = rng.randrange(10)
        seed = 0x36CFCE00 + index
        setup(original, side, seed)
        setup(candidate, side, seed)
        vector_bits = tuple(edges[(index + axis * 2) % len(edges)] for axis in range(3))
        socket = ANIM + 0x7D60 + side * 12
        for machine in (original, candidate):
            machine.cpu.mem_write(socket, struct.pack(">3I", *vector_bits))
        expected = run_original(original)
        actual = run_candidate(candidate)
        if expected != actual:
            raise AssertionError({"edge_case": index, "side": side,
                                  "original": expected[0x8A4:0x8C0].hex(),
                                  "candidate": actual[0x8A4:0x8C0].hex()})
        cases.append({"edge_case": index, "side": side,
                      "socket_bits": [hex(value) for value in vector_bits]})

    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "original_path": {"start": START, "end": END},
        "candidate_symbol": NAME,
        "source_sha256": {
            "baserom.dol": sha(dol_path),
            "research/player_attack_socket_path.cpp": sha(SOURCE),
            "research/player_attack_socket_path.ld": sha(LINKER_SCRIPT),
            "tools/verify_player_attack_socket_setup_path.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/player_attack_socket_path.elf",
        "elf_sha256": sha(elf), "compile_commands": commands,
        "data_dependency": {"normal_punch_radius": "0x800F3EE0 (read from original DOL)"},
        "scope": f"{len(cases)} pristine-DOL comparisons across 0x{START:08X}-0x{END:08X}; all 256 selector-byte values, two randomized player-record fixtures per selector, 64 live-socket IEEE-754 probes, complete 0x1000-byte actor record comparison, and original normal-radius constant read.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
