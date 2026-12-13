"""Compare the audio reader's accepted mode 2/3 setup path with the DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_31, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

READER = 0x801E4B20
ORIGINAL_ENTRY = 0x8007D2FC
SYMBOL = "AudioReaderSupportedModeSetupPath"
CALLBACK_ONE = 0x81F10000
CALLBACK_TWO = 0x81F10010
DEPENDENCIES = (CALLBACK_ONE, CALLBACK_TWO, 0x8007E87C, 0x8007F390,
                0x80089D20, 0x80089DD8)
REPORT = ROOT / "build/research/audio-reader-supported-mode-setup-verification.json"
FUNCTIONS = {SYMBOL: (ORIGINAL_ENTRY, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def invoke(machine, mode):
    cpu = machine.cpu
    for register in range(32):
        cpu.reg_write(UC_PPC_REG_0 + register, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, mode)
    cpu.reg_write(UC_PPC_REG_31, 0xDEADBEEF)
    cpu.emu_start(machine.symbols[SYMBOL], STOP, count=250000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{SYMBOL} did not return for mode {mode}")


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
    logs = {original: [], candidate: []}
    for machine in (original, candidate):
        for address in DEPENDENCIES:
            def dependency(cpu, entry, size, user_data, log=logs[machine]):
                log.append((entry, cpu.reg_read(UC_PPC_REG_3),
                            cpu.reg_read(UC_PPC_REG_4)))
                cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
            machine.cpu.hook_add(UC_HOOK_CODE, dependency,
                                 begin=address, end=address)

    rng = random.Random(0xD2FC23)
    cases = []
    modes = (2, 3)
    flag_combinations = (
        *((a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)),
        (0xFFFFFFFF, 2, 0x80000000),
    )
    halt_variants = [None, *range(5)]
    for mode in modes:
        config_address = 0x80183A50 if mode == 2 else 0x80183A6C
        config_bytes = bytearray(dol.read(config_address, 0x1C))
        struct.pack_into(">I", config_bytes, 0, CALLBACK_ONE)
        for flag_values in flag_combinations:
            for halt_variant in halt_variants:
                reader_state = bytes(rng.randrange(256) for _ in range(0x800))
                halt_code = bytearray(dol.read(0x80088400, 0x100))
                if halt_variant is not None:
                    offset = halt_variant * 4
                    original_word = struct.unpack_from(">I", halt_code, offset)[0]
                    struct.pack_into(">I", halt_code, offset, original_word ^ 1)
                for machine in (original, candidate):
                    machine.cpu.mem_write(READER, reader_state)
                    machine.cpu.mem_write(config_address, bytes(config_bytes))
                    machine.cpu.mem_write(READER + 0x6A8,
                                          struct.pack(">I", CALLBACK_TWO))
                    machine.cpu.mem_write(0x80088400, bytes(halt_code))
                    machine.cpu.mem_write(0x80183A3C,
                                          struct.pack(">I", flag_values[0]))
                    machine.cpu.mem_write(0x80183A38,
                                          struct.pack(">I", flag_values[1]))
                    machine.cpu.mem_write(0x80183A40,
                                          struct.pack(">I", flag_values[2]))
                logs[original].clear()
                logs[candidate].clear()
                invoke(original, mode)
                invoke(candidate, mode)
                if logs[original] != logs[candidate]:
                    raise AssertionError({"mode": mode, "flags": flag_values,
                                          "halt_variant": halt_variant,
                                          "original_calls": logs[original],
                                          "candidate_calls": logs[candidate]})
                for machine in (original, candidate):
                    if machine.cpu.reg_read(UC_PPC_REG_1) != STACK:
                        raise AssertionError({"mode": mode, "error": "stack mismatch"})
                    if machine.cpu.reg_read(UC_PPC_REG_31) != 0xDEADBEEF:
                        raise AssertionError({"mode": mode, "error": "r31 mismatch"})
                for address, size, label in ((READER, 0x800, "reader"),
                                             (0x80088400, 0x100, "DSP image")):
                    expected = bytes(original.cpu.mem_read(address, size))
                    actual = bytes(candidate.cpu.mem_read(address, size))
                    if expected != actual:
                        offset = next(i for i, (a, b) in enumerate(zip(expected, actual))
                                      if a != b)
                        raise AssertionError({"mode": mode, "flags": flag_values,
                                              "halt_variant": halt_variant,
                                              "area": label, "offset": hex(offset),
                                              "original": expected[offset],
                                              "candidate": actual[offset]})
                cases.append({"mode": mode, "flags": flag_values,
                              "halt_variant": halt_variant,
                              "dependency_calls": len(logs[original])})

    source_paths = ["research/audio_stream_helpers_candidates.cpp",
                    "research/audio_copy_adapter_candidates.cpp",
                    "research/audio_stream_helpers_candidates.ld",
                    "tools/verify_audio_reader_supported_mode_setup.py",
                    "tools/ppc_harness.py", "tools/dol.py",
                    "tools/local/research-config.json", "baserom.dol"]
    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "candidate_symbol": SYMBOL,
        "candidate_address": candidate.symbols[SYMBOL],
        "original_entry": ORIGINAL_ENTRY,
        "cases": len(cases),
        "path_only": True,
        "function_inventory_credit": False,
        "byte_coverage_credit": 0,
        "scope": "Compares the func_8007D2FC mode-2/mode-3 setup path through its 8 cache/submit calls. Checks callback order/arguments, full 0x800-byte reader state, 0x100-byte DSP image, stack pointer, and r31. Config callbacks, func_8007E87C, func_8007F390, DCFlushRange, and func_80089DD8 are paired logging stubs; command loop and exception-driven paths are outside scope.",
        "dependency_doubles": [hex(address) for address in DEPENDENCIES],
        "source_sha256": {path: sha(ROOT / path) for path in source_paths},
        "elf_path": "build/research/audio_stream_helpers_candidates.elf",
        "elf_sha256": sha(elf),
        "cases_detail": cases,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases),
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    run()
