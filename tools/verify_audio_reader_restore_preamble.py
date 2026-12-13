"""Differentially verify the bounded opcode-5 restore-entry preamble."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.ppc_const import (UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

READER = 0x801E4B20
ENTRY = 0x8007DCB4
END = 0x8007DCDC
HELPERS = (0x8007DECC, 0x8007DF10)
MMIO = 0xCC003000
SYMBOL = "AudioReaderRestorePreamblePath"
REPORT = ROOT / "build/research/audio-reader-restore-preamble-verification.json"
FUNCTIONS = {SYMBOL: (ENTRY, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def initialize(machine, initial):
    cpu = machine.cpu
    cpu.mem_write(READER, initial)
    cpu.mem_write(READER + 0x6CC, struct.pack(">I", 3))
    cpu.mem_write(READER + 0x6BC, struct.pack(">I", 0xC0DE1234))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_31, READER)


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
    writes = {m: [] for m in machines}
    for machine in machines:
        machine.cpu.mem_map(0xCC000000, 0x10000)
        def end_prefix(cpu, address, size, data, target=machine):
            cpu.reg_write(UC_PPC_REG_PC, STOP)
        machine.cpu.hook_add(UC_HOOK_CODE, end_prefix, begin=END, end=END)
        def mmio_write(cpu, access, address, size, value, data, target=machine):
            writes[target].append((address, size, value & 0xFFFFFFFF))
        machine.cpu.hook_add(UC_HOOK_MEM_WRITE, mmio_write, begin=MMIO, end=MMIO + 3)
        for helper in HELPERS:
            def helper_sink(cpu, address, size, data, target=machine, site=helper):
                calls[target].append(site)
                cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
            machine.cpu.hook_add(UC_HOOK_CODE, helper_sink, begin=helper, end=helper)

    rng = random.Random(0x7DCB4)
    cases = []
    for mode in (0, 2, 3, 4, 0xFFFFFFFF):
        initial = bytes(rng.randrange(256) for _ in range(0x800))
        for machine in machines:
            initialize(machine, initial)
            machine.cpu.mem_write(READER + 0x6CC, struct.pack(">I", mode))
            calls[machine].clear()
            writes[machine].clear()
        original.cpu.emu_start(ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[SYMBOL], STOP, count=10000)
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError(f"preamble did not stop for mode {mode:#x}")
            if machine.cpu.reg_read(UC_PPC_REG_1) != STACK or machine.cpu.reg_read(UC_PPC_REG_31) != READER:
                raise AssertionError("stack/r31 changed")
        expected_calls = list(HELPERS)
        expected_writes = [(MMIO, 4, 0x1000)] if mode == 3 else []
        if calls[original] != expected_calls or calls[candidate] != expected_calls:
            raise AssertionError({"mode": mode, "calls": [calls[m] for m in machines]})
        if writes[original] != expected_writes or writes[candidate] != expected_writes:
            raise AssertionError({"mode": mode, "writes": [writes[m] for m in machines], "expected": expected_writes})
        old = bytes(original.cpu.mem_read(READER, 0x800))
        new = bytes(candidate.cpu.mem_read(READER, 0x800))
        if old != new:
            mismatch = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
            raise AssertionError({"mode": mode, "reader_offset": hex(mismatch), "original": old[mismatch], "candidate": new[mismatch]})
        cases.append({"mode": mode, "helper_order": [hex(x) for x in calls[original]], "mmio_writes": writes[original]})

    paths = ["research/audio_stream_helpers_candidates.cpp", "research/audio_copy_adapter_candidates.cpp",
             "research/audio_stream_helpers_candidates.ld", "tools/verify_audio_reader_restore_preamble.py",
             "tools/ppc_harness.py", "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "candidate_symbol": SYMBOL,
              "candidate_address": candidate.symbols[SYMBOL], "original_entry": ENTRY,
              "original_stop_before_restore_tail": END, "cases": len(cases),
              "path_only": True, "function_inventory_credit": False, "byte_coverage_credit": 0,
              "scope": "Compares opcode-5 restore preamble mode test, conditional MMIO write, completion-flag clear, helper-call order, reader state, stack and r31. Stops before saved CR/LR/GPR restoration and RFI; context helper bodies are paired call sinks.",
              "dependency_doubles": {hex(x): "paired context-helper call sink" for x in HELPERS},
              "source_sha256": {p: sha(ROOT / p) for p in paths},
              "elf_path": "build/research/audio_stream_helpers_candidates.elf", "elf_sha256": sha(elf), "cases_detail": cases}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    run()
