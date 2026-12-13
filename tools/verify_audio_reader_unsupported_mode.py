"""Differentially verify the audio reader's unsupported-mode early return."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

READER = 0x801E4B20
ORIGINAL_ENTRY = 0x8007D2FC
SYMBOL = "AudioReaderUnsupportedModePath"
REPORT = ROOT / "build/research/audio-reader-unsupported-mode-path-verification.json"
FUNCTIONS = {SYMBOL: (ORIGINAL_ENTRY, "gpr")}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified",
                                  "reason": "run in progress"}, indent=2) + "\n",
                     encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "audio_stream_helpers_candidates",
                         extra_sources=(ROOT / "research/audio_copy_adapter_candidates.cpp",))
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    rng = random.Random(0xD2FC)
    modes = [0, 1, 5, 6, 0xFFFFFFFF, 0x80000000, 0x7FFFFFFF]
    while len(modes) < 512:
        mode = rng.getrandbits(32)
        if mode not in (2, 3, 4):
            modes.append(mode)

    for index, mode in enumerate(modes):
        initial = bytes(rng.randrange(256) for _ in range(0x800))
        for machine in (original, candidate):
            machine.cpu.mem_write(READER, initial)
            for register in range(32):
                machine.cpu.reg_write(UC_PPC_REG_0 + register, 0)
            machine.cpu.reg_write(UC_PPC_REG_1, STACK)
            machine.cpu.reg_write(UC_PPC_REG_LR, STOP)
            machine.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            machine.cpu.reg_write(UC_PPC_REG_3, mode)
            machine.cpu.reg_write(UC_PPC_REG_31, 0xDEADBEEF)
            machine.cpu.emu_start(machine.symbols[SYMBOL], STOP, count=10000)
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError(f"{machine} did not return for mode {mode:#x}")

        old_result = original.cpu.reg_read(UC_PPC_REG_3)
        new_result = candidate.cpu.reg_read(UC_PPC_REG_3)
        if old_result != 1 or new_result != old_result:
            raise AssertionError({"case": index, "mode": hex(mode),
                                  "original_return": old_result,
                                  "candidate_return": new_result})
        for machine in (original, candidate):
            if machine.cpu.reg_read(UC_PPC_REG_1) != STACK:
                raise AssertionError({"case": index, "mode": hex(mode),
                                      "error": "stack pointer changed"})
            if machine.cpu.reg_read(UC_PPC_REG_31) != READER:
                raise AssertionError({"case": index, "mode": hex(mode),
                                      "error": "r31 does not match original reader-base value"})
        old_state = bytes(original.cpu.mem_read(READER, 0x800))
        new_state = bytes(candidate.cpu.mem_read(READER, 0x800))
        if old_state != new_state:
            offset = next(i for i, (a, b) in enumerate(zip(old_state, new_state))
                          if a != b)
            raise AssertionError({"case": index, "mode": hex(mode),
                                  "reader_offset": hex(offset),
                                  "original": old_state[offset],
                                  "candidate": new_state[offset]})

    source_paths = ["research/audio_stream_helpers_candidates.cpp",
                    "research/audio_copy_adapter_candidates.cpp",
                    "research/audio_stream_helpers_candidates.ld",
                    "tools/verify_audio_reader_unsupported_mode.py",
                    "tools/ppc_harness.py", "tools/dol.py",
                    "tools/local/research-config.json", "baserom.dol"]
    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "candidate_symbol": SYMBOL,
        "candidate_address": candidate.symbols[SYMBOL],
        "original_entry": ORIGINAL_ENTRY,
        "cases": len(modes),
        "path_only": True,
        "function_inventory_credit": False,
        "byte_coverage_credit": 0,
        "scope": "Compares the func_8007D2FC unsupported-mode path for 512 mode values other than 2, 3, and 4. Checks return value, full 0x800-byte reader state, r1 and r31. Accepted-mode initialization, command handlers, callbacks, and hardware effects are outside this path.",
        "source_sha256": {path: sha(ROOT / path) for path in source_paths},
        "elf_path": "build/research/audio_stream_helpers_candidates.elf",
        "elf_sha256": sha(elf),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(modes),
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    run()
