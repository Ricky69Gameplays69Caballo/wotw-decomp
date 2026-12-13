"""Compare func_8004AFAC's initial target-state and timer path with the DOL."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

NAME = "Func8004AFACStateInitAndTimerPath"
START, END = 0x8004B018, 0x8004B138
SELF, OWNER, TARGET = 0x81330000, 0x81340000, 0x81360000
FPS_GLOBAL = 0x800FC960
REPORT = ROOT / "build/research/player-combat-state-init-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, args):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    (horizontal_bits, vertical_bits, target_state, owner_state, mode,
     owner_flags, owner_word, fps) = args
    cpu.mem_write(SELF, bytes(0x400))
    cpu.mem_write(OWNER, bytes(0xB400))
    cpu.mem_write(TARGET, bytes(0xB400))
    cpu.mem_write(SELF + 0x64, struct.pack(">I", OWNER))
    cpu.mem_write(SELF + 0x150, struct.pack(">I", horizontal_bits))
    cpu.mem_write(SELF + 0x154, struct.pack(">I", vertical_bits))
    cpu.mem_write(SELF + 0xAC, bytes((0xA5,)))
    cpu.mem_write(OWNER + 0xB36C, bytes((owner_state,)))
    cpu.mem_write(OWNER + 0x873C, struct.pack(">H", owner_word))
    cpu.mem_write(OWNER + 0x87AE, bytes((mode,)))
    cpu.mem_write(OWNER + 0xB3E0, struct.pack(">I", owner_flags))
    cpu.mem_write(TARGET + 0xB36C, bytes((target_state,)))
    cpu.mem_write(FPS_GLOBAL, struct.pack(">I", fps))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, TARGET)
    cpu.reg_write(UC_PPC_REG_31, SELF)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)

    rng = random.Random(0x4B018)
    cases = []
    float_edges = (0x00000000, 0x80000000, 0x3F800000, 0x3DCCCCCD,
                   0xBF800000, 0x7F800000, 0xFF800000, 0x7FC00001,
                   0x7F7FFFFF, 0x00000001)
    fps_edges = (1, 2, 24, 30, 31, 60, 120, 0x7FFFFFFF, 0xFFFFFFFF)
    for i in range(512):
        if i < 128:
            horizontal = float_edges[i % len(float_edges)]
            vertical = float_edges[(i * 3 + 1) % len(float_edges)]
        else:
            horizontal = rng.getrandbits(32)
            vertical = rng.getrandbits(32)
        cases.append((horizontal, vertical, i % 256, (i * 13) % 256,
                      (0, 2, 7, 99)[i % 4], rng.getrandbits(32),
                      rng.getrandbits(16), fps_edges[i % len(fps_edges)] if i < 128
                      else rng.choice(fps_edges)))

    for index, args in enumerate(cases):
        fixture(original, args)
        fixture(candidate, args)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=1000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_owner = bytes(original.cpu.mem_read(OWNER, 0xB400))
        expected_target = bytes(original.cpu.mem_read(TARGET, 0xB400))

        candidate.call(NAME, SELF, TARGET)
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_owner = bytes(candidate.cpu.mem_read(OWNER, 0xB400))
        actual_target = bytes(candidate.cpu.mem_read(TARGET, 0xB400))
        if (expected_self, expected_owner, expected_target) != (
                actual_self, actual_owner, actual_target):
            mismatch = next((i for i, (a, b) in enumerate(zip(expected_self, actual_self))
                             if a != b), None)
            if mismatch is None:
                mismatch = next((0x10000 + i for i, (a, b) in enumerate(zip(expected_owner, actual_owner))
                                 if a != b), None)
            if mismatch is None:
                mismatch = next((0x20000 + i for i, (a, b) in enumerate(zip(expected_target, actual_target))
                                 if a != b), None)
            raise AssertionError({"case": index, "args": args, "mismatch_offset": hex(mismatch),
                                  "original": expected_self[mismatch] if mismatch < 0x400 else None,
                                  "candidate": actual_self[mismatch] if mismatch < 0x400 else None,
                                  "timer_bits": {"original": [hex(struct.unpack(">I", expected_self[o:o+4])[0]) for o in (0x150, 0x154)],
                                                 "candidate": [hex(struct.unpack(">I", actual_self[o:o+4])[0]) for o in (0x150, 0x154)]}})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_state_init.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; covers the type-2 target-state latch, FPS-scaled positive timer decay, signed zero, negative values, subnormals, infinities, NaNs, and randomized float bit patterns. Compares the full instance, owner, and target objects. The subsequent target eligibility and collision-table branches are outside this path claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
