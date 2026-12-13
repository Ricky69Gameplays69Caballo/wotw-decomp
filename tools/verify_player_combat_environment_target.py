"""Compare func_8004AFAC's environment target-eligibility lookup with the DOL."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_7, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "Func8004AFACEnvironmentTargetEligibilityPath"
START, END = 0x8004B138, 0x8004B19C
SELF, OWNER = 0x81330000, 0x81340000
GAME, ENVIRONMENT, OBJECT = 0x81000000, 0x81900000, 0x81B00000
GAME_GLOBAL = 0x801A5B44
REPORT = ROOT / "build/research/player-combat-environment-target-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, index, self_mode, object_flag):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(SELF, bytes(0x400))
    cpu.mem_write(OWNER, bytes(0xB400))
    cpu.mem_write(GAME, bytes(0x2E000))
    cpu.mem_write(OBJECT, bytes(0x100))
    cpu.mem_write(SELF + 0x64, struct.pack(">I", OWNER))
    cpu.mem_write(SELF + 0x300, struct.pack(">I", self_mode))
    cpu.mem_write(OWNER + 0x87AE, bytes((index,)))
    cpu.mem_write(ENVIRONMENT + index * 0x1BB0 + 0x3E40, struct.pack(">I", OBJECT))
    cpu.mem_write(OBJECT + 0x7B, bytes((object_flag,)))
    cpu.mem_write(GAME + 0x2D87C, struct.pack(">I", ENVIRONMENT))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(STACK - 0x100, bytes((i * 7) & 0xFF for i in range(0x100)))
    cpu.mem_write(STACK - 0x80, bytes(4))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_7, index)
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
    rng = random.Random(0x4B138)
    cases = []
    for i in range(768):
        index = (0xC7, 0x63, i % 256)[i % 3]
        self_mode = 0 if i % 4 else 1
        flag = rng.choice((0, 1, 2, 0xFF))
        cases.append((index, self_mode, flag))

    for case, (index, self_mode, flag) in enumerate(cases):
        fixture(original, index, self_mode, flag)
        fixture(candidate, index, self_mode, flag)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=500)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": case, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_flag = bytes(original.cpu.mem_read(STACK - 0x80, 4))
        expected_context = (bytes(original.cpu.mem_read(SELF, 0x400)),
                            bytes(original.cpu.mem_read(OWNER, 0xB400)),
                            bytes(original.cpu.mem_read(OBJECT, 0x100)))

        candidate_result = candidate.call(NAME, SELF)
        actual_context = (bytes(candidate.cpu.mem_read(SELF, 0x400)),
                          bytes(candidate.cpu.mem_read(OWNER, 0xB400)),
                          bytes(candidate.cpu.mem_read(OBJECT, 0x100)))
        expected_value = struct.unpack(">I", expected_flag)[0]
        if candidate_result != expected_value or expected_context != actual_context:
            raise AssertionError({"case": case, "index": index, "self_mode": self_mode,
                                  "object_flag": flag, "expected": expected_value,
                                  "actual": candidate_result,
                                  "context_equal": expected_context == actual_context})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_environment_target.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; compares the local eligibility result, full instance, owner and selected object. Covers self+0x300 override, sentinels 0xC7 and 0x63, all byte indices and object flag values 0, 1, 2 and 255. Later global target-state and distance conditions are outside this path claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
