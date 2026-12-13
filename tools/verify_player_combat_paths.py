"""Differentially verify func_8004AFAC's no-target early return path."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_FPR1,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "Func8004AFACNullTargetPath"
START = 0x8004AFAC
SELF, OWNER, TARGET_SLOT, TARGET, OUTPUT = (
    0x81330000, 0x81340000, 0x81360000, 0x81370000, 0x81380000)
REPORT = ROOT / "build/research/player-combat-null-target-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, rng):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(SELF, bytes(0x400))
    cpu.mem_write(OWNER, bytes(0x9000))
    cpu.mem_write(TARGET_SLOT, bytes(0x20))
    cpu.mem_write(TARGET, bytes(0x100))
    guard = bytes(rng.getrandbits(8) for _ in range(0x20))
    cpu.mem_write(OUTPUT - 0x10, guard)
    cpu.mem_write(SELF + 0x64, struct.pack(">I", OWNER))
    cpu.mem_write(SELF + 0x68, struct.pack(">I", TARGET_SLOT))
    cpu.mem_write(TARGET_SLOT, struct.pack(">I", 0) + bytes(0x1C))
    cpu.mem_write(OWNER + 0x87B8, struct.pack(">I", 0))
    initial = bytes(rng.getrandbits(8) for _ in range(0x30))
    cpu.mem_write(OUTPUT, initial)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, SELF)
    cpu.reg_write(UC_PPC_REG_4, OUTPUT)
    cpu.reg_write(UC_PPC_REG_5, TARGET)
    saved = {}
    for i in range(14, 32):
        value = rng.getrandbits(32)
        cpu.reg_write(UC_PPC_REG_0 + i, value)
        saved[i] = value
    return guard, initial, saved


def run_candidate(machine, saved):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    for i, value in saved.items():
        cpu.reg_write(UC_PPC_REG_0 + i, value)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, SELF)
    cpu.reg_write(UC_PPC_REG_4, OUTPUT)
    cpu.reg_write(UC_PPC_REG_5, TARGET)
    cpu.emu_start(machine.symbols[NAME], STOP, count=500)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"candidate stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original": (START, "fpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, "fpr")}, elf=elf)
    for index in range(256):
        original_guard, original_initial, original_saved = fixture(original, random.Random(0x4AFAC + index))
        candidate_guard, candidate_initial, candidate_saved = fixture(candidate, random.Random(0x4AFAC + index))
        if original_guard != candidate_guard or original_initial != candidate_initial:
            raise AssertionError("random fixture generation diverged")

        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=500)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError(f"original stopped at {original.cpu.reg_read(UC_PPC_REG_PC):#x}")
        expected_fpr = original.cpu.reg_read(UC_PPC_REG_FPR1)
        expected_output = bytes(original.cpu.mem_read(OUTPUT - 0x10, 0x40))
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_owner = bytes(original.cpu.mem_read(OWNER + 0x87B8, 4))
        expected_saved = {i: original.cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)}

        run_candidate(candidate, candidate_saved)
        actual_fpr = candidate.cpu.reg_read(UC_PPC_REG_FPR1)
        actual_output = bytes(candidate.cpu.mem_read(OUTPUT - 0x10, 0x40))
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_owner = bytes(candidate.cpu.mem_read(OWNER + 0x87B8, 4))
        actual_saved = {i: candidate.cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)}
        if (expected_fpr, expected_output, expected_self, expected_owner, expected_saved) != (
                actual_fpr, actual_output, actual_self, actual_owner, actual_saved):
            raise AssertionError({"case": index, "expected_fpr": expected_fpr,
                                  "actual_fpr": actual_fpr,
                                  "output_equal": expected_output == actual_output,
                                  "self_equal": expected_self == actual_self,
                                  "owner_equal": expected_owner == actual_owner,
                                  "expected_saved": expected_saved,
                                  "actual_saved": actual_saved,
                                  "fixtures": (original_guard.hex(), original_initial.hex(),
                                               original_saved, candidate_saved)})
        if original.cpu.reg_read(UC_PPC_REG_1) != STACK or candidate.cpu.reg_read(UC_PPC_REG_1) != STACK:
            raise AssertionError("stack pointer was not restored")

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": 256,
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_paths.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": "256 pristine-DOL executions of func_8004AFAC's early exit when the current target handle and owner pending-target field are both null. Compares FPR1, output vector plus surrounding guards, the full 0x400-byte instance, owner field, preserved GPR14-GPR31 and restored stack. The normal target-processing branch is outside this path claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": 256, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
