"""Differentially verify the audio reader's opcode-6 double-submit path."""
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
SUBMIT = 0x81F70000
STATUS_COMMAND = 0x80183B10
SYMBOL = "AudioReaderOpcode6DoubleSubmitPath"
REPORT = ROOT / "build/research/audio-reader-opcode6-verification.json"
FUNCTIONS = {SYMBOL: (0x8007D678, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def invoke(machine):
    cpu = machine.cpu
    for register in range(32):
        cpu.reg_write(UC_PPC_REG_0 + register, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_31, READER)
    cpu.emu_start(machine.symbols[SYMBOL], STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{SYMBOL} did not return")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_31) != READER:
        raise AssertionError("opcode-6 path did not restore stack/r31")


def run():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified", "reason": "run in progress"},
                                 indent=2) + "\n", encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "audio_stream_helpers_candidates",
                         extra_sources=(ROOT / "research/audio_copy_adapter_candidates.cpp",))
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    machines = (original, candidate)
    calls = {machine: [] for machine in machines}
    results = {machine: (0, 0) for machine in machines}
    call_indices = {machine: 0 for machine in machines}

    for machine in machines:
        def submit(cpu, address, size, user_data, target=machine):
            index = call_indices[target]
            args = (cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4))
            calls[target].append(args)
            result_values = results[target]
            cpu.reg_write(UC_PPC_REG_3, result_values[min(index, 1)])
            call_indices[target] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, submit, begin=SUBMIT, end=SUBMIT)

    rng = random.Random(0xD678)
    return_values = (0, 1, 0xFFFFFFFF)
    cases = []
    for first_result in return_values:
        for second_result in return_values:
            initial = bytes(rng.randrange(256) for _ in range(0x800))
            for machine in machines:
                machine.cpu.mem_write(READER, initial)
                machine.cpu.mem_write(READER + 0x6A4, struct.pack(">I", SUBMIT))
                machine.cpu.mem_write(READER + 0x6BC, struct.pack(">I", 0xC0DE1234))
                calls[machine].clear()
                call_indices[machine] = 0
                results[machine] = (first_result, second_result)

            invoke(original)
            invoke(candidate)
            expected = [(READER + 0x700, 8), (STATUS_COMMAND, 8)]
            if calls[original] != expected or calls[candidate] != expected:
                raise AssertionError({"returns": (hex(first_result), hex(second_result)),
                                      "original_calls": calls[original],
                                      "candidate_calls": calls[candidate],
                                      "expected": expected})
            for machine in machines:
                state = bytes(machine.cpu.mem_read(READER, 0x800))
                if state[0x6BC:0x6C0] != bytes(4):
                    raise AssertionError({"returns": (hex(first_result), hex(second_result)),
                                          "error": "completion flag not cleared"})
            old = bytes(original.cpu.mem_read(READER, 0x800))
            new = bytes(candidate.cpu.mem_read(READER, 0x800))
            if old != new:
                mismatch = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
                raise AssertionError({"returns": (hex(first_result), hex(second_result)),
                                      "reader_offset": hex(mismatch),
                                      "original": old[mismatch], "candidate": new[mismatch]})
            cases.append({"first_submit_return": first_result,
                          "second_submit_return": second_result,
                          "calls": calls[original]})

    source_paths = ["research/audio_stream_helpers_candidates.cpp",
                    "research/audio_copy_adapter_candidates.cpp",
                    "research/audio_stream_helpers_candidates.ld",
                    "tools/verify_audio_reader_opcode6.py", "tools/ppc_harness.py",
                    "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "candidate_symbol": SYMBOL,
              "candidate_address": candidate.symbols[SYMBOL],
              "original_entry": 0x8007D678, "cases": len(cases),
              "path_only": True, "function_inventory_credit": False,
              "byte_coverage_credit": 0,
              "scope": "Compares opcode 6's two fixed eight-byte submit calls and completion-flag clear for all nine pairs of callback returns from {0, 1, 0xFFFFFFFF}. Checks both call arguments/order, full 0x800-byte reader state, stack pointer and r31. The submit callback is a paired dependency double.",
              "dependency_doubles": {hex(SUBMIT): "ordered two-call submit callback"},
              "source_sha256": {path: sha(ROOT / path) for path in source_paths},
              "elf_path": "build/research/audio_stream_helpers_candidates.elf",
              "elf_sha256": sha(elf), "cases_detail": cases}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases),
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    run()
