"""Verify the no-stored-target copy path in func_8004AFAC."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_27,
                               UC_PPC_REG_30, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACNoStoredTargetPath"
START, END = 0x8004B7A8, 0x8004B840
SELF, SOURCE, TARGET_DATA = 0x81330000, 0x81600000, 0x81610000
FRAME = STACK - 0x100
REPORT = ROOT / "build/research/player-combat-no-stored-target-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reset(machine, seed, position):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    self_bytes = bytearray(rng.getrandbits(8) for _ in range(0x400))
    self_bytes[0x2C2] = 0xFF
    cpu.mem_write(SELF, bytes(self_bytes))
    cpu.mem_write(SOURCE, struct.pack(">3I", *position))
    cpu.mem_write(TARGET_DATA, bytes(rng.getrandbits(8) for _ in range(0x40)))
    cpu.mem_write(FRAME, bytes(rng.getrandbits(8) for _ in range(0x200)))
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_27, SOURCE)
    cpu.reg_write(UC_PPC_REG_30, TARGET_DATA)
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
    reached = {"value": False}
    def stop(cpu, address, size, data):
        if address == END:
            reached["value"] = True
            cpu.reg_write(UC_PPC_REG_PC, STOP)
    original.cpu.hook_add(UC_HOOK_CODE, stop, begin=END, end=END)

    rng = random.Random(0xB820)
    cases = []
    for index in range(256):
        words = tuple(rng.getrandbits(32) for _ in range(3))
        cases.append((0xB820 + index, words))

    for case_num, (seed, position) in enumerate(cases):
        reset(original, seed, position)
        reached["value"] = False
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100)
        if not reached["value"]:
            raise AssertionError({"case": case_num, "stage": "original path end",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_frame = bytes(original.cpu.mem_read(FRAME + 0x20, 0x60))
        expected_target = bytes(original.cpu.mem_read(TARGET_DATA, 0x20))

        reset(candidate, seed, position)
        candidate.call(NAME, SELF, SOURCE, TARGET_DATA, FRAME)
        actual_frame = bytes(candidate.cpu.mem_read(FRAME + 0x20, 0x60))
        actual_target = bytes(candidate.cpu.mem_read(TARGET_DATA, 0x20))
        if (expected_frame, expected_target) != (actual_frame, actual_target):
            raise AssertionError({"case": case_num,
                                  "frame_expected": expected_frame.hex(),
                                  "frame_actual": actual_frame.hex(),
                                  "target_expected": expected_target.hex(),
                                  "target_actual": actual_target.hex()})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_no_stored_target.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases)} pristine-DOL comparisons from 0x{START:08X} through 0x{END:08X}, covering the signed -1 stored-target branch. Compares scratch-frame and target-data writes for 256 randomized position bit patterns. Other stored-index branches are outside scope."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
