"""Differentially compare audio reader opcode 3/4 handler paths."""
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
SUBMIT = 0x81F40000
FLUSH = 0x80089D20
INVALIDATE = 0x80089DD8
COPY = 0x8007D120
ARAM = 0xE0000000
ARAM_SIZE = 0x10000
REPORT = ROOT / "build/research/audio-reader-aram-cache-paths-verification.json"
FUNCTIONS = {
    "AudioReaderOpcode3CopyFlushPath": (0x8007D748, None),
    "AudioReaderOpcode4CopySubmitPath": (0x8007D7E4, None),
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
    cpu.emu_start(machine.symbols[symbol], STOP, count=1000000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        regs = [cpu.reg_read(UC_PPC_REG_3 + i) for i in range(4)]
        raise AssertionError(f"{symbol} did not return: pc={cpu.reg_read(UC_PPC_REG_PC):#x}, regs={regs}, len={bytes(cpu.mem_read(READER + 0x702, 2)).hex()}")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_31) != READER:
        raise AssertionError(f"{symbol} failed to restore stack/context registers")


def run():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified", "reason": "run in progress"}, indent=2) + "\n", encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "audio_stream_helpers_candidates",
                         extra_sources=(ROOT / "research/audio_copy_adapter_candidates.cpp",))
    machines = (PowerPCMachine(dol, FUNCTIONS), PowerPCMachine(dol, FUNCTIONS, elf=elf))
    for machine in machines:
        machine.cpu.mem_map(ARAM, ARAM_SIZE)
    calls = {machine: [] for machine in machines}
    for machine in machines:
        def callback(cpu, address, size, user_data, target=machine):
            calls[target].append((address, cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
            cpu.reg_write(UC_PPC_REG_3, 1 if address == 0x8007D120 else 0)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, callback, begin=FLUSH, end=FLUSH)
        machine.cpu.hook_add(UC_HOOK_CODE, callback, begin=INVALIDATE, end=INVALIDATE)
        machine.cpu.hook_add(UC_HOOK_CODE, callback, begin=SUBMIT, end=SUBMIT)
        # func_8007D120 is real DOL code and is intentionally not hooked.
        def submit(cpu, address, size, user_data, target=machine):
            calls[target].append((address, cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
            cpu.reg_write(UC_PPC_REG_3, 0)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, submit, begin=SUBMIT, end=SUBMIT)

    rng = random.Random(0xD748D7E4)
    cases = []
    lengths = (0, 1, 2, 3, 4, 7, 8, 31, 256, 0x7FFF, 0x8000, 0x8001, 0xFFFF)
    offsets = (0x900, 0x901, 0x902, 0x903, 0x6F0, 0x70C)
    for symbol in FUNCTIONS:
        for length in lengths:
            for offset in offsets:
                state = bytearray(rng.randrange(256) for _ in range(0x10000))
                # Keep opcode-4 external input and opcode-3 destination inside mapped RAM.
                address = READER + offset
                state[0x702:0x704] = struct.pack("<H", length)
                state[0x704:0x708] = struct.pack("<I", address)
                state[0x390:0x394] = struct.pack(">I", 0x20000000 if (length + offset) % 2 else 0)
                state[0x6A4:0x6A8] = struct.pack(">I", SUBMIT)
                for machine in machines:
                    machine.cpu.mem_write(READER, bytes(state))
                    calls[machine].clear()
                invoke(machines[0], symbol)
                invoke(machines[1], symbol)
                if calls[machines[0]] != calls[machines[1]]:
                    raise AssertionError({"entry": symbol, "length": length, "offset": offset,
                                          "original_calls": calls[machines[0]],
                                          "candidate_calls": calls[machines[1]]})
                first = bytes(machines[0].cpu.mem_read(READER, len(state)))
                second = bytes(machines[1].cpu.mem_read(READER, len(state)))
                if first != second:
                    mismatch = next(i for i, (a, b) in enumerate(zip(first, second)) if a != b)
                    raise AssertionError({"entry": symbol, "length": length, "offset": offset,
                                          "reader_offset": hex(mismatch), "original": first[mismatch],
                                          "candidate": second[mismatch]})
                cases.append({"entry": symbol, "length": length, "offset": offset})

    # Exercise the real ARAM address window with explicitly mapped fixture RAM.
    aram_destination = ARAM + 0x2000
    for length in (1, 3, 16, 33):
        for misalignment in (0, 1):
            state = bytearray(rng.randrange(256) for _ in range(0x10000))
            destination = aram_destination + misalignment
            state[0x702:0x704] = struct.pack("<H", length)
            state[0x704:0x708] = struct.pack("<I", destination)
            state[0x390:0x394] = struct.pack(">I", 0)
            state[0x6A4:0x6A8] = struct.pack(">I", SUBMIT)
            for machine in machines:
                machine.cpu.mem_write(READER, bytes(state))
                machine.cpu.mem_write(aram_destination, bytes(0x100))
                calls[machine].clear()
            invoke(machines[0], "AudioReaderOpcode3CopyFlushPath")
            invoke(machines[1], "AudioReaderOpcode3CopyFlushPath")
            if calls[machines[0]] != calls[machines[1]]:
                raise AssertionError({"entry": "opcode3_aram_destination", "length": length,
                                      "misalignment": misalignment,
                                      "original_calls": calls[machines[0]],
                                      "candidate_calls": calls[machines[1]]})
            first_reader = bytes(machines[0].cpu.mem_read(READER, 0x10000))
            second_reader = bytes(machines[1].cpu.mem_read(READER, 0x10000))
            first_aram = bytes(machines[0].cpu.mem_read(aram_destination, 0x100))
            second_aram = bytes(machines[1].cpu.mem_read(aram_destination, 0x100))
            if first_reader != second_reader or first_aram != second_aram:
                raise AssertionError({"entry": "opcode3_aram_destination", "length": length,
                                      "misalignment": misalignment,
                                      "reader_equal": first_reader == second_reader,
                                      "aram_equal": first_aram == second_aram})
            cases.append({"entry": "opcode3_aram_destination", "length": length,
                          "misalignment": misalignment})

    aram_source = ARAM + 0x4000
    for length in (1, 3, 16, 33):
        for flags in (0, 0x10000000):
            state = bytearray(rng.randrange(256) for _ in range(0x10000))
            state[0x702:0x704] = struct.pack("<H", length)
            state[0x704:0x708] = struct.pack("<I", aram_source)
            state[0x390:0x394] = struct.pack(">I", flags)
            state[0x6A4:0x6A8] = struct.pack(">I", SUBMIT)
            source_bytes = bytes((i * 29 + length + flags) & 0xFF for i in range(0x100))
            for machine in machines:
                machine.cpu.mem_write(READER, bytes(state))
                machine.cpu.mem_write(aram_source, source_bytes)
                calls[machine].clear()
            invoke(machines[0], "AudioReaderOpcode4CopySubmitPath")
            invoke(machines[1], "AudioReaderOpcode4CopySubmitPath")
            if calls[machines[0]] != calls[machines[1]]:
                raise AssertionError({"entry": "opcode4_aram_source", "length": length,
                                      "flags": hex(flags), "original_calls": calls[machines[0]],
                                      "candidate_calls": calls[machines[1]]})
            first_reader = bytes(machines[0].cpu.mem_read(READER, 0x10000))
            second_reader = bytes(machines[1].cpu.mem_read(READER, 0x10000))
            if first_reader != second_reader:
                mismatch = next(i for i, (a, b) in enumerate(zip(first_reader, second_reader)) if a != b)
                raise AssertionError({"entry": "opcode4_aram_source", "length": length,
                                      "flags": hex(flags), "reader_offset": hex(mismatch)})
            cases.append({"entry": "opcode4_aram_source", "length": length,
                          "flags": hex(flags)})

    # Force the documented copy-failure return in both executions. The original
    # helper and candidate adapter are paired dependency doubles; the handler's
    # 0xAA staging fill and subsequent submit behavior remain under test.
    candidate_copy = machines[1].symbols["audio_copy_payload_abi"]
    failure_enabled = {machine: False for machine in machines}
    forced_copy_calls = {machine: [] for machine in machines}
    copy_addresses = ((machines[0], COPY), (machines[1], candidate_copy))
    for machine, address in copy_addresses:
        def fail_copy(cpu, pc, size, user_data, target=machine, entry=address):
            if not failure_enabled[target]:
                return
            arguments = tuple(cpu.reg_read(UC_PPC_REG_3 + i) for i in range(4))
            forced_copy_calls[target].append((entry, arguments))
            context = READER if target is machines[0] else arguments[3]
            cpu.mem_write(context + 0x6EC, struct.pack(">I", 0))
            cpu.reg_write(UC_PPC_REG_3, 0)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, fail_copy, begin=address, end=address)

    for length in (1, 8, 31, 257):
        state = bytearray(rng.randrange(256) for _ in range(0x10000))
        source = READER + 0x1200
        state[0x702:0x704] = struct.pack("<H", length)
        state[0x704:0x708] = struct.pack("<I", source)
        state[0x390:0x394] = struct.pack(">I", 0)
        state[0x6A4:0x6A8] = struct.pack(">I", SUBMIT)
        for machine in machines:
            machine.cpu.mem_write(READER, bytes(state))
            calls[machine].clear()
            forced_copy_calls[machine].clear()
            failure_enabled[machine] = True
        invoke(machines[0], "AudioReaderOpcode4CopySubmitPath")
        invoke(machines[1], "AudioReaderOpcode4CopySubmitPath")
        for machine in machines:
            failure_enabled[machine] = False
        if calls[machines[0]] != calls[machines[1]]:
            raise AssertionError({"entry": "opcode4_copy_failure", "length": length,
                                  "original_calls": calls[machines[0]],
                                  "candidate_calls": calls[machines[1]]})
        if len(forced_copy_calls[machines[0]]) != 1 or len(forced_copy_calls[machines[1]]) != 1:
            raise AssertionError({"entry": "opcode4_copy_failure", "length": length,
                                  "copy_calls": {"original": forced_copy_calls[machines[0]],
                                                 "candidate": forced_copy_calls[machines[1]]}})
        original_args = forced_copy_calls[machines[0]][0][1]
        candidate_args = forced_copy_calls[machines[1]][0][1]
        if original_args[:3] != candidate_args[:3] or candidate_args[3] != READER:
            raise AssertionError({"entry": "opcode4_copy_failure_arguments", "length": length,
                                  "original": original_args, "candidate": candidate_args})
        first = bytes(machines[0].cpu.mem_read(READER, 0x10000))
        second = bytes(machines[1].cpu.mem_read(READER, 0x10000))
        if first != second:
            mismatch = next(i for i, (a, b) in enumerate(zip(first, second)) if a != b)
            raise AssertionError({"entry": "opcode4_copy_failure", "length": length,
                                  "reader_offset": hex(mismatch),
                                  "original": first[mismatch:mismatch + max(1, length)].hex(),
                                  "candidate": second[mismatch:mismatch + max(1, length)].hex()})
        if first[0x708:0x708 + length] != bytes([0xAA]) * length:
            raise AssertionError({"entry": "opcode4_copy_failure", "length": length,
                                  "staging": first[0x708:0x708 + length].hex()})
        cases.append({"entry": "opcode4_copy_failure", "length": length,
                      "paired_copy_failure_dependency": True})

    sources = ["research/audio_stream_helpers_candidates.cpp", "research/audio_copy_adapter_candidates.cpp",
               "research/audio_stream_helpers_candidates.ld",
               "tools/verify_audio_reader_aram_cache_paths.py", "tools/ppc_harness.py", "tools/dol.py",
               "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "candidate_symbols": {name: machines[1].symbols[name] for name in FUNCTIONS},
              "original_entries": {name: address for name, (address, _) in FUNCTIONS.items()},
              "cases": len(cases), "path_only": True, "function_inventory_credit": False,
              "byte_coverage_credit": 0,
              "scope": "Compares opcode 3/4 mapped-RAM paths for 13 payload lengths and six offsets, including source/destination alignments, flag states, zero length, and opcode-4 length cap. Adds ARAM-window opcode-3 destination and opcode-4 source cases with explicitly mapped fixture RAM, plus controlled copy-failure cases that exercise the 0xAA staging fill. The copy failure is a paired dependency double; the handler's fill, reader state, cache/submit calls, ARAM memory, and stack remain compared.",
              "source_sha256": {path: sha(ROOT / path) for path in sources},
              "elf_path": "build/research/audio_stream_helpers_candidates.elf",
              "elf_sha256": sha(elf), "cases_detail": cases}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    run()
