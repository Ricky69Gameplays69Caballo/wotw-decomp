"""Verify func_8004AFAC's selection-flag and retry-state updates."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_22,
                               UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

NAME = "Func8004AFACTargetRetryStatePath"
START, END = 0x8004B4E4, 0x8004B568
SELF = 0x81330000
REPORT = ROOT / "build/research/player-combat-retry-state-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, flags, state, retry_count, step, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(SELF, bytes(rng.getrandbits(8) for _ in range(0x400)))
    cpu.mem_write(SELF + 0x2C, struct.pack(">I", state))
    cpu.mem_write(SELF + 0x30, struct.pack(">I", retry_count))
    cpu.mem_write(SELF + 0x2EC, bytes((step,)))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_22, flags)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    rng = random.Random(0xB4E4)
    retry_edges = (0, 1, 2, 3, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF)
    state_edges = (0, 1, 2, 3, 0xFFFFFFFF)
    step_edges = (0, 1, 0x5E, 0x5F, 0x60, 0x7F, 0x80, 0xFF)
    cases = []
    for index in range(512):
        flags = index if index < 32 else rng.getrandbits(32)
        state = state_edges[index % len(state_edges)] if index < 64 else rng.getrandbits(32)
        retry = retry_edges[(index // 5) % len(retry_edges)] if index < 128 else rng.getrandbits(32)
        step = step_edges[index % len(step_edges)] if index < 128 else rng.randrange(256)
        cases.append((flags, state, retry, step, 0xB4E4 + index))

    for index, case in enumerate(cases):
        fixture(original, *case)
        fixture(candidate, *case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=500)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected = bytes(original.cpu.mem_read(SELF, 0x400))
        candidate.call(NAME, SELF, case[0])
        actual = bytes(candidate.cpu.mem_read(SELF, 0x400))
        if expected != actual:
            raise AssertionError({"case": index, "fixture": case[:4],
                                  "state": (expected[0x2C:0x34].hex(), actual[0x2C:0x34].hex()),
                                  "step": (expected[0x2EC], actual[0x2EC]),
                                  "float_field": (expected[0x10:0x14].hex(), actual[0x10:0x14].hex())})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_retry_state.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; compares all instance bytes. Covers flag masks, prior state, retry-counter signed boundaries/wrap, signed-byte threshold and step wrapping.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
