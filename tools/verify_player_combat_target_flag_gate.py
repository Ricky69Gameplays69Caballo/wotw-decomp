"""Verify func_8004AFAC's selected-record/owner flag gate."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_21,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "Func8004AFACTargetFlagGatePath"
START, END = 0x8004B41C, 0x8004B448
RECORD_FLAGS, OWNER_FLAGS = 0x8017D03C, 0x81430000
REPORT = ROOT / "build/research/player-combat-target-flag-gate-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, record_offset, record_bits, owner_bits, prior, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(STACK - 0x100, bytes(rng.getrandbits(8) for _ in range(0x200)))
    cpu.mem_write(STACK - 0x100 + 0x7C, struct.pack(">I", prior))
    cpu.mem_write(STACK - 0x100 + 0x8C, struct.pack(">I", record_offset))
    cpu.mem_write(RECORD_FLAGS + record_offset, struct.pack(">H", record_bits))
    cpu.mem_write(OWNER_FLAGS, struct.pack(">H", owner_bits))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_21, OWNER_FLAGS + 0x78C4)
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
    rng = random.Random(0xB41C)
    cases = []
    for index in range(512):
        record_offset = rng.randrange(256) * 14
        record_bits = rng.getrandbits(16)
        owner_bits = rng.getrandbits(16)
        # Exhaust all four gate combinations repeatedly.
        gate = index % 4
        record_bits = (record_bits | 0x40) if gate & 1 else (record_bits & ~0x40)
        owner_bits = (owner_bits | 0x100) if gate & 2 else (owner_bits & ~0x100)
        prior = rng.getrandbits(32)
        cases.append((record_offset, record_bits, owner_bits, prior, 0xB41C + index))

    for index, case in enumerate(cases):
        record_offset, record_bits, owner_bits, prior, seed = case
        fixture(original, *case)
        fixture(candidate, *case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=300)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected = struct.unpack(">I", bytes(original.cpu.mem_read(STACK - 0x100 + 0x7C, 4)))[0]
        actual = candidate.call(NAME, RECORD_FLAGS, record_offset, OWNER_FLAGS, prior)
        if expected != actual:
            raise AssertionError({"case": index, "flags": (hex(record_bits), hex(owner_bits)),
                                  "prior": hex(prior), "expected": hex(expected), "actual": hex(actual)})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_target_flag_gate.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; covers both halfword flag gates, the preserved incoming local value when neither bit is set, and randomized record offsets/prior values.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
