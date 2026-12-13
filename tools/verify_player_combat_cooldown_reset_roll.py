"""Verify the cooldown reset and threshold roll in func_8004AFAC."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACCooldownResetRollPath"
START, RAND = 0x8004BCBC, 0x800827AC
END_INDEXED = 0x8004BD20
SELF, OUTPUT = 0x81330000, 0x81E00000
FRAME = STACK - 0x100
REPORT = ROOT / "build/research/player-combat-cooldown-reset-roll-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reset(machine, case_num, signed_threshold, random_value, frame_flag, target_index):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(0xBCBC + case_num)
    body = bytearray(rng.getrandbits(8) for _ in range(0x400))
    body[8:12] = struct.pack(">I", target_index & 0xFFFFFFFF)
    body[0x2EF] = signed_threshold & 0xFF
    cpu.mem_write(SELF, bytes(body))
    frame = bytearray(rng.getrandbits(8) for _ in range(0x200))
    frame[0x74:0x78] = struct.pack(">I", frame_flag)
    cpu.mem_write(FRAME, bytes(frame))
    cpu.mem_write(OUTPUT, bytes([0x5A]) * 0x20)
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    capture = {"rand_value": 0, "calls": 0, "route": None}

    def random_stub(cpu, address, size, data):
        capture["calls"] += 1
        cpu.reg_write(UC_PPC_REG_0 + 3, capture["rand_value"])
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def stop(cpu, address, size, data):
        if address == END_INDEXED and capture["route"] is None:
            capture["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, random_stub, begin=RAND, end=RAND)
    original.cpu.hook_add(UC_HOOK_CODE, stop, begin=END_INDEXED, end=END_INDEXED)

    rng = random.Random(0xBD20)
    cases = []
    for threshold in range(-128, 128):
        roll_values = (0, max(0, min(99, threshold - 1)),
                       max(0, min(99, threshold)), 99)
        for frame_flag in (0, 1):
            for target_index in (-1, 7):
                for position, residue in enumerate(roll_values):
                    quotient = (threshold + frame_flag + position) % 10000
                    value = quotient * 100 + residue
                    cases.append((threshold, value, frame_flag, target_index))
    for index in range(512):
        threshold = rng.randrange(-128, 128)
        cases.append((threshold, rng.randrange(0x7FFFFFFF), rng.randrange(2),
                      rng.choice((-1, 0, 1, 0x1234))))

    for case_num, (threshold, random_value, frame_flag, target_index) in enumerate(cases):
        reset(original, case_num, threshold, random_value, frame_flag, target_index)
        capture.update(rand_value=random_value, calls=0, route=None)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=120)
        route = capture["route"]
        if route is None or capture["calls"] != 1:
            raise AssertionError({"case": case_num, "route": route,
                                  "calls": capture["calls"],
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_body = bytes(original.cpu.mem_read(SELF, 0x400))

        reset(candidate, case_num, threshold, random_value, frame_flag, target_index)
        actual_route = candidate.call(NAME, SELF, FRAME, random_value, OUTPUT)
        actual_calls = struct.unpack(">I", candidate.cpu.mem_read(OUTPUT, 4))[0]
        actual_body = bytes(candidate.cpu.mem_read(SELF, 0x400))
        if (route, expected_body) != (actual_route, actual_body) or actual_calls != 1:
            raise AssertionError({"case": case_num,
                                  "input": (threshold, random_value, frame_flag, target_index),
                                  "expected_route": hex(route), "actual_route": hex(actual_route),
                                  "expected_body": expected_body.hex(), "actual_body": actual_body.hex(),
                                  "actual_calls": actual_calls})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_cooldown_reset_roll.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases)} pristine-DOL cases from 0x{START:08X} through 0x{END_INDEXED:08X}; covers all signed threshold bytes, random residues around each threshold, both frame flags, and stored target index -1/present. rand() is intercepted at 0x{RAND:08X}."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
