"""Differentially verify opcode 8's four-byte status serialization path."""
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
ENTRY = 0x8007D8D4
DISPATCH_LOOP = 0x8007D64C
SYMBOL = "AudioReaderOpcode8StatusPath"
REPORT = ROOT / "build/research/audio-reader-opcode8-status-verification.json"
FUNCTIONS = {SYMBOL: (ENTRY, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def invoke(machine, entry):
    cpu = machine.cpu
    for register in range(32):
        cpu.reg_write(UC_PPC_REG_0 + register, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_31, READER)
    cpu.emu_start(entry, STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("opcode-8 handler did not reach its paired stop")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_31) != READER:
        raise AssertionError("opcode-8 handler changed stack/r31")


def run():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified", "reason": "run in progress"}, indent=2) + "\n", encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "audio_stream_helpers_candidates",
                         extra_sources=(ROOT / "research/audio_copy_adapter_candidates.cpp",))
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    machines = (original, candidate)
    calls = {m: [] for m in machines}
    returns = {m: 0 for m in machines}
    for machine in machines:
        def submit(cpu, address, size, data, target=machine):
            pointer = cpu.reg_read(UC_PPC_REG_3)
            length = cpu.reg_read(UC_PPC_REG_4)
            payload = bytes(cpu.mem_read(pointer, length))
            calls[target].append((pointer, length, payload))
            cpu.reg_write(UC_PPC_REG_3, returns[target])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, submit, begin=SUBMIT, end=SUBMIT)
        if machine is original:
            def dispatch_stop(cpu, address, size, data):
                cpu.reg_write(UC_PPC_REG_PC, STOP)
            machine.cpu.hook_add(UC_HOOK_CODE, dispatch_stop,
                                 begin=DISPATCH_LOOP, end=DISPATCH_LOOP)

    rng = random.Random(0xD8D4)
    cases = []
    for result in (0, 1, 0xFFFFFFFF):
        initial = bytes(rng.randrange(256) for _ in range(0x800))
        completion = rng.randrange(1, 0xFFFFFFFF)
        saved_offset = rng.randrange(1, 0xFFFFFFFF)
        for machine in machines:
            machine.cpu.mem_write(READER, initial)
            machine.cpu.mem_write(READER + 0x6BC, struct.pack(">I", completion))
            machine.cpu.mem_write(READER + 0x6D4, struct.pack(">I", saved_offset))
            machine.cpu.mem_write(READER + 0x6A4, struct.pack(">I", SUBMIT))
            calls[machine].clear()
            returns[machine] = result
        invoke(original, ENTRY)
        invoke(candidate, candidate.symbols[SYMBOL])
        expected_payload = bytearray(initial)
        expected_payload[0x702:0x704] = b"\x04\x00"
        expected_payload[0x704:0x708] = struct.pack("<I", saved_offset)
        expected_payload[0x708:0x70C] = struct.pack(">I", completion)
        expected_call = (READER + 0x700, 12, bytes(expected_payload[0x700:0x70C]))
        if calls[original] != [expected_call] or calls[candidate] != [expected_call]:
            raise AssertionError({"return": result, "old": calls[original], "new": calls[candidate], "expected": expected_call})
        old = bytes(original.cpu.mem_read(READER, 0x800))
        new = bytes(candidate.cpu.mem_read(READER, 0x800))
        if old != new:
            mismatch = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
            raise AssertionError({"return": result, "reader_offset": hex(mismatch), "original": old[mismatch], "candidate": new[mismatch]})
        cases.append({"submit_return": result, "submit_length": 12,
                      "completion": hex(completion), "saved_offset": hex(saved_offset),
                      "payload": expected_call[2].hex()})

    paths = ["research/audio_stream_helpers_candidates.cpp", "research/audio_copy_adapter_candidates.cpp",
             "research/audio_stream_helpers_candidates.ld", "tools/verify_audio_reader_opcode8_status.py",
             "tools/ppc_harness.py", "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "candidate_symbol": SYMBOL,
              "candidate_address": candidate.symbols[SYMBOL], "original_entry": ENTRY,
              "cases": len(cases), "path_only": True, "function_inventory_credit": False,
              "byte_coverage_credit": 0,
              "scope": "Compares opcode-8 completion-word copy, little-endian saved-offset serialization, four-byte payload length, 12-byte submit and reader state for three callback returns. Nonzero original callback routes to the paired dispatcher stop; submit is a paired callback sink.",
              "dependency_doubles": {hex(SUBMIT): "submit callback returning configured status",
                                     hex(DISPATCH_LOOP): "parser-loop stop for nonzero submit status"},
              "source_sha256": {p: sha(ROOT / p) for p in paths},
              "elf_path": "build/research/audio_stream_helpers_candidates.elf",
              "elf_sha256": sha(elf), "cases_detail": cases}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    run()
