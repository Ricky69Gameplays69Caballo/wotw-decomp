"""Verify func_8004AFAC's shared target-update call and returned-vector compare."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_14, UC_PPC_REG_17, UC_PPC_REG_23,
                               UC_PPC_REG_30, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACTargetUpdateComparePath"
START, HELPER, RESUME, END = 0x8004B8FC, 0x8004A1B4, 0x8004B918, 0x8004B94C
SELF, TARGET_DATA, OUTPUT_ARGS = 0x81330000, 0x81610000, 0x81E00000
FRAME = STACK - 0x100
REPORT = ROOT / "build/research/player-combat-target-update-compare-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reset(machine, case, candidate_bits, updated_bits, context, auxiliary, previous):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    seed = 0xB8FC + case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    self_data[0x2D0:0x2D2] = b"\x91\x27"
    cpu.mem_write(SELF, bytes(self_data))
    cpu.mem_write(TARGET_DATA, bytes(rng.getrandbits(8) for _ in range(0x40)))
    frame = bytearray(rng.getrandbits(8) for _ in range(0x200))
    frame[0x28:0x34] = struct.pack(">3I", *candidate_bits)
    cpu.mem_write(FRAME, bytes(frame))
    cpu.mem_write(OUTPUT_ARGS, bytes([0x5A]) * 0x20)
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_14, previous)
    cpu.reg_write(UC_PPC_REG_17, context)
    cpu.reg_write(UC_PPC_REG_23, auxiliary)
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
    captures = {"args": None, "finished": False}

    def dependency(cpu, address, size, data):
        captures["args"] = tuple(cpu.reg_read(UC_PPC_REG_3 + i) for i in range(4))
        cpu.mem_write(cpu.reg_read(UC_PPC_REG_1) + 0x38,
                      struct.pack(">3I", *captures["updated_bits"]))
        cpu.reg_write(UC_PPC_REG_PC, RESUME)

    def stop(cpu, address, size, data):
        if address == END:
            captures["finished"] = True
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, dependency, begin=HELPER, end=HELPER)
    original.cpu.hook_add(UC_HOOK_CODE, stop, begin=END, end=END)

    rng = random.Random(0xB94C)
    edge_bits = (0x00000000, 0x80000000, 0x00000001, 0x007FFFFF,
                 0x00800000, 0x3F800000, 0xBF800000, 0x41200000,
                 0x7F7FFFFF, 0xFF7FFFFF)
    cases = []
    for index in range(256):
        if index < 80:
            expected_bits = tuple(edge_bits[(index + axis * 3) % len(edge_bits)] for axis in range(3))
        else:
            expected_bits = tuple((rng.randrange(255) << 23) | rng.getrandbits(23) for _ in range(3))
        if index % 4 == 0:
            returned_bits = expected_bits
            if index % 8 == 0:
                returned_bits = tuple((value ^ 0x80000000) if value in (0, 0x80000000) else value
                                      for value in expected_bits)
        else:
            changed_axis = index % 3
            values = list(expected_bits)
            values[changed_axis] ^= 1
            returned_bits = tuple(values)
        cases.append((expected_bits, returned_bits, 0x81400000 + index * 4,
                      0x81480000 + index * 4, index & 1))

    for case_num, (candidate_bits, updated_bits, context, auxiliary, previous) in enumerate(cases):
        reset(original, case_num, candidate_bits, updated_bits, context, auxiliary, previous)
        captures.update(args=None, finished=False, updated_bits=updated_bits)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=300)
        if not captures["finished"] or captures["args"] is None:
            raise AssertionError({"case": case_num, "stage": "original helper/compare path",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC)),
                                  "capture": captures})
        expected_args = captures["args"]
        expected_match = original.cpu.reg_read(UC_PPC_REG_14)
        expected_halfword = bytes(original.cpu.mem_read(SELF + 0x2D0, 2))
        expected_frame = bytes(original.cpu.mem_read(FRAME + 0x28, 0x1C))

        reset(candidate, case_num, candidate_bits, updated_bits, context, auxiliary, previous)
        candidate.cpu.mem_write(FRAME + 0x38, struct.pack(">3I", *updated_bits))
        actual_match = candidate.call(NAME, SELF, context, TARGET_DATA, auxiliary,
                                      FRAME, previous, OUTPUT_ARGS)
        actual_args = struct.unpack(">4I", candidate.cpu.mem_read(OUTPUT_ARGS, 16))
        actual_halfword = bytes(candidate.cpu.mem_read(SELF + 0x2D0, 2))
        actual_frame = bytes(candidate.cpu.mem_read(FRAME + 0x28, 0x1C))
        if (expected_args, expected_match, expected_halfword, expected_frame) != (
                actual_args, actual_match, actual_halfword, actual_frame):
            raise AssertionError({"case": case_num,
                                  "expected": (expected_args, expected_match, expected_halfword.hex(), expected_frame.hex()),
                                  "actual": (actual_args, actual_match, actual_halfword.hex(), actual_frame.hex())})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_target_update_compare.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases)} pristine-DOL comparisons from 0x{START:08X} through the return comparison at 0x{END:08X}; func_8004A1B4 is intercepted at its entry and supplied the fixed returned-vector fixture. Compares call arguments, instance halfword clear, preserved frame vector, and the exact three-coordinate match flag."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
