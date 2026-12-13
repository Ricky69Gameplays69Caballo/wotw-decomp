"""Compare the audio reader's opcode 1/2 payload handlers against the DOL."""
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
SUBMIT_CALLBACK = 0x81F30000
REPORT = ROOT / "build/research/audio-reader-payload-handlers-verification.json"
FUNCTIONS = {
    "AudioReaderOpcode1CopySendPath": (0x8007D6B8, None),
    "AudioReaderOpcode2CopySendPath": (0x8007D6F8, None),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def invoke(machine, symbol):
    cpu = machine.cpu
    for register in range(32):
        cpu.reg_write(UC_PPC_REG_0 + register, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_31, READER)
    cpu.emu_start(machine.symbols[symbol], STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{symbol} did not return")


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
    calls = {original: [], candidate: []}
    submit_result = {original: 0, candidate: 0}
    for machine in (original, candidate):
        def submit(cpu, address, size, user_data, target=machine):
            calls[target].append((cpu.reg_read(UC_PPC_REG_3),
                                  cpu.reg_read(UC_PPC_REG_4)))
            cpu.reg_write(UC_PPC_REG_3, submit_result[target])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, submit,
                             begin=SUBMIT_CALLBACK, end=SUBMIT_CALLBACK)

    rng = random.Random(0xD6B8D6F8)
    lengths = (0, 1, 2, 3, 4, 7, 8, 12, 15, 16, 31, 64, 255, 1024)
    offsets = (0x900, 0x901, 0x902, 0x903, 0x6F0, 0x6FC, 0x704, 0x70C)
    cases = []
    for symbol in FUNCTIONS:
        for source_offset in offsets:
            for length in lengths:
                initial = bytes(rng.randrange(256) for _ in range(0x1800))
                for machine in (original, candidate):
                    machine.cpu.mem_write(READER, initial)
                    machine.cpu.mem_write(READER + 0x6A4,
                                          struct.pack(">I", SUBMIT_CALLBACK))
                    machine.cpu.mem_write(READER + 0x702,
                                          struct.pack("<H", length))
                    machine.cpu.mem_write(READER + 0x704,
                                          struct.pack("<I", source_offset))
                    calls[machine].clear()
                submit_result[original] = 0
                submit_result[candidate] = 0
                invoke(original, symbol)
                invoke(candidate, symbol)
                if calls[original] != calls[candidate]:
                    raise AssertionError({"entry": symbol, "offset": hex(source_offset),
                                          "length": length,
                                          "original_calls": calls[original],
                                          "candidate_calls": calls[candidate]})
                expected_call_length = (8 if symbol == "AudioReaderOpcode1CopySendPath"
                                        else length + 8)
                expected = [(READER + 0x700, expected_call_length)]
                if calls[original] != expected:
                    raise AssertionError({"entry": symbol, "offset": hex(source_offset),
                                          "length": length, "calls": calls[original],
                                          "expected": expected})
                for machine in (original, candidate):
                    if machine.cpu.reg_read(UC_PPC_REG_1) != STACK:
                        raise AssertionError({"entry": symbol, "error": "stack mismatch"})
                    if machine.cpu.reg_read(UC_PPC_REG_31) != READER:
                        raise AssertionError({"entry": symbol, "error": "r31 mismatch"})
                expected_state = bytes(original.cpu.mem_read(READER, 0x1800))
                actual_state = bytes(candidate.cpu.mem_read(READER, 0x1800))
                if expected_state != actual_state:
                    mismatch = next(i for i, (a, b) in enumerate(zip(expected_state,
                                                                      actual_state))
                                    if a != b)
                    raise AssertionError({"entry": symbol, "offset": hex(source_offset),
                                          "length": length,
                                          "reader_offset": hex(mismatch),
                                          "original": expected_state[mismatch],
                                          "candidate": actual_state[mismatch],
                                          "initial_source": initial[source_offset:source_offset + 8].hex(),
                                          "original_source": bytes(original.cpu.mem_read(
                                              READER + source_offset, 8)).hex(),
                                          "candidate_source": bytes(candidate.cpu.mem_read(
                                              READER + source_offset, 8)).hex(),
                                          "original_header": bytes(original.cpu.mem_read(
                                              READER + 0x700, 8)).hex(),
                                          "candidate_header": bytes(candidate.cpu.mem_read(
                                              READER + 0x700, 8)).hex()})
                cases.append({"entry": symbol, "source_offset": source_offset,
                              "length": length, "submit_length": expected_call_length})

    source_paths = ["research/audio_stream_helpers_candidates.cpp",
                    "research/audio_copy_adapter_candidates.cpp",
                    "research/audio_stream_helpers_candidates.ld",
                    "tools/verify_audio_reader_payload_handlers.py",
                    "tools/ppc_harness.py", "tools/dol.py",
                    "tools/local/research-config.json", "baserom.dol"]
    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "candidate_symbols": {name: candidate.symbols[name] for name in FUNCTIONS},
        "original_entries": {name: address for name, (address, _) in FUNCTIONS.items()},
        "cases": len(cases),
        "path_only": True,
        "function_inventory_credit": False,
        "byte_coverage_credit": 0,
        "scope": "Compares opcode 1 and opcode 2 payload handlers for 14 payload lengths and eight source offsets, including source/destination overlaps and all source alignments. Checks full 0x1800-byte reader memory, callback command-buffer/length arguments, stack pointer, and r31. The submit callback returns zero; opcode-2 error handling and hardware/cache effects are outside scope.",
        "dependency_doubles": {hex(SUBMIT_CALLBACK): "successful command submit callback"},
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
