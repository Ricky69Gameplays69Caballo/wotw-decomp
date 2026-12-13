"""Verify func_8004AFAC's valid selected-target setup path."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_17, UC_PPC_REG_22, UC_PPC_REG_23,
                               UC_PPC_REG_30, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACSelectedTargetSetupPath"
START, HELPER = 0x8004B73C, 0x8004A1B4
SELF, GLOBAL, TABLE = 0x81330000, 0x81600000, 0x81700000
FRAME = STACK - 0x100
OUTPUT = 0x81E00000
REPORT = ROOT / "build/research/player-combat-selected-target-setup-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reset(machine, index, selector_mode, seed, vector_words, context, target_context, auxiliary):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(SELF, bytes(rng.getrandbits(8) for _ in range(0x400)))
    cpu.mem_write(GLOBAL, bytes(0x2D880))
    cpu.mem_write(TABLE, bytes(0x58000))
    cpu.mem_write(FRAME, bytes([0xA5]) * 0x200)
    cpu.mem_write(OUTPUT, bytes([0x5A]) * 0x20)
    cpu.mem_write(0x801A5B44, struct.pack(">I", GLOBAL))
    cpu.mem_write(GLOBAL + 0x2D87C, struct.pack(">I", TABLE))
    record = TABLE + index * 0x1BB0 + 0x22AC
    cpu.mem_write(record + 0x1B6C, struct.pack(">3I", *vector_words))
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_3, index)
    cpu.reg_write(UC_PPC_REG_17, context)
    cpu.reg_write(UC_PPC_REG_22, selector_mode)
    cpu.reg_write(UC_PPC_REG_23, auxiliary)
    cpu.reg_write(UC_PPC_REG_30, target_context)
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
    captured = {original: None}
    def intercept(cpu, address, size, data):
        captured[original] = {
            "args": tuple(cpu.reg_read(UC_PPC_REG_3 + i) for i in range(4)),
            "target_frame": cpu.reg_read(UC_PPC_REG_3 + 2),
        }
        cpu.reg_write(UC_PPC_REG_PC, STOP)
    original.cpu.hook_add(UC_HOOK_CODE, intercept, begin=HELPER, end=HELPER)

    rng = random.Random(0xB734)
    cases = []
    for index in range(256):
        selected_index = index % 50
        selector_mode = (0, 2, 0x100, 0xFE)[index % 4]  # bit 0 clear: enters this branch
        words = tuple(rng.getrandbits(32) for _ in range(3))
        context = 0x81340000 + index * 4
        target_context = 0x81400000 + index * 4
        auxiliary = 0x814F0000 + index * 4
        cases.append((selected_index, selector_mode, 0xB734 + index,
                      words, context, target_context, auxiliary))

    for case_num, (index, mode, seed, vector_words, context, target_context, auxiliary) in enumerate(cases):
        reset(original, index, mode, seed, vector_words, context, target_context, auxiliary)
        captured[original] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=300)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP or captured[original] is None:
            raise AssertionError({"case": case_num, "stage": "original helper call",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected = captured[original]
        expected_vector = bytes(original.cpu.mem_read(FRAME + 0x28, 12))
        expected_index = bytes(original.cpu.mem_read(SELF + 8, 4))
        expected_clear = bytes(original.cpu.mem_read(SELF + 0x2D0, 2))

        reset(candidate, index, mode, seed, vector_words, context, target_context, auxiliary)
        candidate.call(NAME, SELF, index, mode, context, FRAME, target_context,
                       auxiliary, OUTPUT)
        actual_args = struct.unpack(">4I", candidate.cpu.mem_read(OUTPUT, 16))
        actual_vector = bytes(candidate.cpu.mem_read(FRAME + 0x28, 12))
        actual_index = bytes(candidate.cpu.mem_read(SELF + 8, 4))
        actual_clear = bytes(candidate.cpu.mem_read(SELF + 0x2D0, 2))
        if (expected["args"], expected_vector, expected_index, expected_clear) != (
                actual_args, actual_vector, actual_index, actual_clear):
            raise AssertionError({"case": case_num,
                                  "expected": (expected, expected_vector.hex(), expected_index.hex(), expected_clear.hex()),
                                  "actual": (actual_args, actual_vector.hex(), actual_index.hex(), actual_clear.hex())})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_selected_target_setup.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases)} pristine-DOL comparisons from 0x{START:08X} to the dependency call at 0x{HELPER:08X}; selected indices cover all 50 actor slots, mode bit 0 selects the verified branch, and vector data, instance writes, and dependency arguments are compared. The func_8004AB18 selection body and func_8004A1B4 internals are separate dependencies; the candidate records the prepared call arguments for comparison rather than invoking the helper."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
