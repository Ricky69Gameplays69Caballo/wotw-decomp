"""Differentially verify opcode 14's pre-restore stop sequence."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

READER = 0x801E4B20
ENTRY = 0x8007DC84
END = 0x8007DCB4
MMIO_WRITES = ((0xCC003004, 4, 0), (0xCC002002, 2, 0))
SYMBOL = "AudioReaderOpcode14StopPath"
REPORT = ROOT / "build/research/audio-reader-opcode14-stop-verification.json"
FUNCTIONS = {SYMBOL: (ENTRY, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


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
    writes = {m: [] for m in machines}
    for machine in machines:
        machine.cpu.mem_map(0xCC000000, 0x10000)
        if machine is original:
            def end_prefix(cpu, address, size, data):
                cpu.reg_write(UC_PPC_REG_PC, STOP)
            machine.cpu.hook_add(UC_HOOK_CODE, end_prefix, begin=END, end=END)
        def mmio_write(cpu, access, address, size, value, data, target=machine):
            writes[target].append((address, size, value & 0xFFFFFFFF))
        machine.cpu.hook_add(UC_HOOK_MEM_WRITE, mmio_write,
                             begin=0xCC002000, end=0xCC003007)

    rng = random.Random(0xDC84)
    cases = []
    msr_inputs = (0x00002000, 0x00010000, 0x00018000, 0x00008000)
    for index, msr_value in enumerate(msr_inputs):
        initial = bytes(rng.randrange(256) for _ in range(0x800))
        offset = 0x10203040 ^ (index * 0x01010101)
        initial = bytearray(initial)
        initial[0x704:0x708] = struct.pack("<I", offset)
        for machine in machines:
            machine.cpu.mem_write(READER, bytes(initial))
            for register in range(32):
                machine.cpu.reg_write(UC_PPC_REG_0 + register, 0)
            machine.cpu.reg_write(UC_PPC_REG_1, STACK)
            machine.cpu.reg_write(UC_PPC_REG_LR, STOP)
            machine.cpu.reg_write(UC_PPC_REG_MSR, msr_value)
            machine.cpu.reg_write(UC_PPC_REG_31, READER)
            writes[machine].clear()
        try:
            original.cpu.emu_start(ENTRY, STOP, count=10000)
        except Exception as error:
            raise RuntimeError({"side": "original", "msr_input": hex(msr_value),
                                "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC)), "error": str(error)}) from error
        try:
            candidate.cpu.emu_start(candidate.symbols[SYMBOL], STOP, count=10000)
        except Exception as error:
            raise RuntimeError({"side": "candidate", "msr_input": hex(msr_value),
                                "pc": hex(candidate.cpu.reg_read(UC_PPC_REG_PC)), "error": str(error)}) from error
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"msr_input": hex(msr_value), "error": "did not stop before restore tail"})
            if machine.cpu.reg_read(UC_PPC_REG_1) != STACK or machine.cpu.reg_read(UC_PPC_REG_31) != READER:
                raise AssertionError("stack/r31 changed")
            if writes[machine] != list(MMIO_WRITES):
                raise AssertionError({"msr_input": hex(msr_value), "writes": writes[machine]})
        old = bytes(original.cpu.mem_read(READER, 0x800))
        new = bytes(candidate.cpu.mem_read(READER, 0x800))
        if old != new:
            mismatch = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
            raise AssertionError({"msr_input": hex(msr_value), "reader_offset": hex(mismatch), "old": old[mismatch], "new": new[mismatch]})
        old_msr = original.cpu.reg_read(UC_PPC_REG_MSR)
        new_msr = candidate.cpu.reg_read(UC_PPC_REG_MSR)
        if old_msr != new_msr:
            raise AssertionError({"msr_input": hex(msr_value), "old_msr": hex(old_msr), "new_msr": hex(new_msr)})
        if struct.unpack(">I", old[0x370:0x374])[0] != offset:
            raise AssertionError("saved offset was not copied into reader+0x370")
        cases.append({"input_msr": hex(msr_value), "output_msr": hex(old_msr),
                      "saved_offset": hex(offset), "mmio_writes": writes[original]})

    paths = ["research/audio_stream_helpers_candidates.cpp", "research/audio_copy_adapter_candidates.cpp",
             "research/audio_stream_helpers_candidates.ld", "tools/verify_audio_reader_opcode14_stop.py",
             "tools/ppc_harness.py", "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "candidate_symbol": SYMBOL,
              "candidate_address": candidate.symbols[SYMBOL], "original_entry": ENTRY,
              "original_stop_before_opcode5_restore": END, "cases": len(cases),
              "path_only": True, "function_inventory_credit": False, "byte_coverage_credit": 0,
              "scope": "Compares opcode-14 saved-offset copy, MSR bit clear, ordered MMIO stop writes, reader state, output MSR, stack and r31. Stops at the opcode-5 restore entry; following interrupt context restore is outside scope.",
              "source_sha256": {p: sha(ROOT / p) for p in paths},
              "elf_path": "build/research/audio_stream_helpers_candidates.elf",
              "elf_sha256": sha(elf), "cases_detail": cases}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    run()
