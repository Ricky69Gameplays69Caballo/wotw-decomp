"""Differentially verify opcode 11's linked-record serialization path."""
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
HEAD = 0x800030C8
SUBMIT = 0x81F70000
ENTRY = 0x8007D91C
DISPATCH_LOOP = 0x8007D64C
SYMBOL = "AudioReaderOpcode11RecordPath"
REPORT = ROOT / "build/research/audio-reader-opcode11-records-verification.json"
FUNCTIONS = {SYMBOL: (ENTRY, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def put32(cpu, address, value):
    cpu.mem_write(address, struct.pack(">I", value & 0xFFFFFFFF))


def make_fixture(cpu, top_count):
    top_base = 0x80200000
    top_nodes = [top_base + i * 0x400 for i in range(top_count + (1 if top_count == 64 else 0))]
    for index, node in enumerate(top_nodes):
        next_node = top_nodes[index + 1] if index + 1 < len(top_nodes) else 0
        put32(cpu, node + 4, next_node)
        put32(cpu, node, 0xA0000000 + index * 3)
        put32(cpu, node + 0x14, 0xA0000001 + index * 3)
        put32(cpu, node + 0x18, 0xA0000002 + index * 3)
    put32(cpu, HEAD, top_nodes[0] if top_count else 0)


def invoke(machine, entry):
    cpu = machine.cpu
    for register in range(32):
        cpu.reg_write(UC_PPC_REG_0 + register, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_31, READER)
    cpu.emu_start(entry, STOP, count=200000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("opcode-11 path did not reach its paired stop")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_31) != READER:
        raise AssertionError("opcode-11 path changed stack/r31")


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
    results = {m: 0 for m in machines}
    for machine in machines:
        def submit(cpu, address, size, data, target=machine):
            pointer = cpu.reg_read(UC_PPC_REG_3)
            length = cpu.reg_read(UC_PPC_REG_4)
            calls[target].append((pointer, length, bytes(cpu.mem_read(pointer, length))))
            cpu.reg_write(UC_PPC_REG_3, results[target])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, submit, begin=SUBMIT, end=SUBMIT)
        if machine is original:
            def stop_dispatch(cpu, address, size, data):
                cpu.reg_write(UC_PPC_REG_PC, STOP)
            machine.cpu.hook_add(UC_HOOK_CODE, stop_dispatch,
                                 begin=DISPATCH_LOOP, end=DISPATCH_LOOP)

    rng = random.Random(0xD91C)
    configurations = [(0, 0), (1, 0), (3, 1), (64, 0)]
    cases = []
    for top_count, result in configurations:
        initial = bytes(rng.randrange(256) for _ in range(0x10000))
        for machine in machines:
            machine.cpu.mem_write(READER, initial)
            put32(machine.cpu, READER + 0x6A4, SUBMIT)
            calls[machine].clear()
            results[machine] = result
            make_fixture(machine.cpu, top_count)
        invoke(original, ENTRY)
        invoke(candidate, candidate.symbols[SYMBOL])
        old = bytes(original.cpu.mem_read(READER, 0x10000))
        new = bytes(candidate.cpu.mem_read(READER, 0x10000))
        if len(calls[original]) != 1 or calls[original] != calls[candidate]:
            raise AssertionError({"top_count": top_count, "old_call": calls[original], "new_call": calls[candidate],
                                  "old_reader_header": old[0x700:0x710].hex(),
                                  "new_reader_header": new[0x700:0x710].hex()})
        if old != new:
            mismatch = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
            raise AssertionError({"top_count": top_count, "reader_offset": hex(mismatch), "original": old[mismatch], "candidate": new[mismatch]})
        pointer, length, payload = calls[original][0]
        cases.append({"input_top_nodes": top_count, "submit_return": result,
                      "serialized_length": length, "serialized_hex": payload.hex()})

    paths = ["research/audio_stream_helpers_candidates.cpp", "research/audio_copy_adapter_candidates.cpp",
             "research/audio_stream_helpers_candidates.ld", "tools/verify_audio_reader_opcode11_records.py",
             "tools/ppc_harness.py", "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "candidate_symbol": SYMBOL,
              "candidate_address": candidate.symbols[SYMBOL], "original_entry": ENTRY,
              "cases": len(cases), "path_only": True, "function_inventory_credit": False,
              "byte_coverage_credit": 0,
              "scope": "Compares opcode-11's four-word linked-record serialization, top-level count, 64-record cap, command length, callback, and full 0x10000 reader buffer. Submit callback and nonzero parser-loop destination are paired sinks.",
              "dependency_doubles": {hex(SUBMIT): "submit callback sink",
                                     hex(DISPATCH_LOOP): "parser-loop stop for nonzero status"},
              "source_sha256": {p: sha(ROOT / p) for p in paths},
              "elf_path": "build/research/audio_stream_helpers_candidates.elf",
              "elf_sha256": sha(elf), "cases_detail": cases}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    run()
