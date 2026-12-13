"""Compare command-read iterations for all empty handlers against the DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

READER = 0x801E4B20
ORIGINAL_ENTRY = 0x8007D560
SYMBOL = "AudioReaderCommandReadDispatchPath"
READ_COUNT_CALLBACK = 0x81F20000
READ_COMMAND_CALLBACK = 0x81F20010
DISPATCH_JOIN = 0x8007D63C
OS_REPORT = 0x8008A9B4
STREAM_ERROR = 0x8007DE68
REPORT = ROOT / "build/research/audio-reader-command-dispatch-path-verification.json"
FUNCTIONS = {SYMBOL: (ORIGINAL_ENTRY, None)}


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
    cpu.emu_start(machine.symbols[SYMBOL], STOP, count=100000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{SYMBOL} did not reach its comparison endpoint")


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
    machines = (original, candidate)
    logs = {machine: [] for machine in machines}
    read_indices = {machine: 0 for machine in machines}
    read_sequences = {machine: [] for machine in machines}
    opcodes = {machine: 0 for machine in machines}
    command_status = {machine: 0 for machine in machines}

    for machine in machines:
        def read_count(cpu, address, size, user_data, target=machine):
            index = read_indices[target]
            values = read_sequences[target]
            result = values[min(index, len(values) - 1)]
            read_indices[target] += 1
            logs[target].append(("read_count", result))
            cpu.reg_write(UC_PPC_REG_3, result)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

        def read_command(cpu, address, size, user_data, target=machine):
            buffer_address = cpu.reg_read(UC_PPC_REG_3)
            logs[target].append(("read_command", buffer_address, command_status[target]))
            cpu.mem_write(buffer_address, bytes((opcodes[target], 0x12, 0x34, 0x56,
                                                0x78, 0x9A, 0xBC, 0xDE)))
            if command_status[target] == 0:
                cpu.mem_write(READER + 0x6BC, struct.pack(">I", 1))
            cpu.reg_write(UC_PPC_REG_3, command_status[target])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

        def error_sink(cpu, address, size, user_data, target=machine):
            if address == OS_REPORT:
                logs[target].append(("OSReport", cpu.reg_read(UC_PPC_REG_3),
                                     cpu.reg_read(UC_PPC_REG_4)))
            else:
                logs[target].append(("func_8007DE68", cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_3, 0)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

        machine.cpu.hook_add(UC_HOOK_CODE, read_count,
                             begin=READ_COUNT_CALLBACK, end=READ_COUNT_CALLBACK)
        machine.cpu.hook_add(UC_HOOK_CODE, read_command,
                             begin=READ_COMMAND_CALLBACK, end=READ_COMMAND_CALLBACK)
        machine.cpu.hook_add(UC_HOOK_CODE, error_sink,
                             begin=OS_REPORT, end=OS_REPORT)
        machine.cpu.hook_add(UC_HOOK_CODE, error_sink,
                             begin=STREAM_ERROR, end=STREAM_ERROR)
        if machine is original:
            def stop_at_dispatch_join(cpu, address, size, user_data):
                cpu.reg_write(UC_PPC_REG_PC, STOP)
            machine.cpu.hook_add(UC_HOOK_CODE, stop_at_dispatch_join,
                                 begin=DISPATCH_JOIN, end=DISPATCH_JOIN)

    rng = random.Random(0xD560)
    count_values = (1, 7, 0x8008, 0x8009, 0x10000, 0xFFFFFFFF)
    cases = []
    for opcode in (0, 7, 9, 10, 13):
        for count_index, count_value in enumerate(count_values):
            case_index = len(cases)
            state = bytes(rng.randrange(256) for _ in range(0x800))
            status_flag = 0xBEEF0000 | case_index
            for machine in machines:
                machine.cpu.mem_write(READER, state)
                machine.cpu.mem_write(READER + 0x69C,
                                      struct.pack(">I", READ_COUNT_CALLBACK))
                machine.cpu.mem_write(READER + 0x6A0,
                                      struct.pack(">I", READ_COMMAND_CALLBACK))
                machine.cpu.mem_write(0x80183A4C, struct.pack(">I", status_flag))
                logs[machine].clear()
                read_indices[machine] = 0
                read_sequences[machine] = [0, count_value]
                opcodes[machine] = opcode
                command_status[machine] = 0

            invoke(original)
            invoke(candidate)
            if logs[original] != logs[candidate]:
                raise AssertionError({"opcode": opcode, "count": hex(count_value),
                                      "original_calls": logs[original],
                                      "candidate_calls": logs[candidate]})
            for machine in machines:
                if machine.cpu.reg_read(UC_PPC_REG_1) != STACK:
                    raise AssertionError({"opcode": opcode, "count": hex(count_value),
                                          "error": "stack pointer mismatch"})
                if machine.cpu.reg_read(UC_PPC_REG_31) != READER:
                    raise AssertionError({"opcode": opcode, "count": hex(count_value),
                                          "error": "reader context register mismatch"})
            for address, size, label in ((READER, 0x800, "reader state"),
                                         (0x80183A4C, 4, "dispatch flag")):
                expected = bytes(original.cpu.mem_read(address, size))
                actual = bytes(candidate.cpu.mem_read(address, size))
                if expected != actual:
                    offset = next(i for i, (a, b) in enumerate(zip(expected, actual))
                                  if a != b)
                    raise AssertionError({"opcode": opcode, "count": hex(count_value),
                                          "area": label, "offset": hex(offset),
                                          "original": expected[offset],
                                          "candidate": actual[offset]})
            cases.append({"opcode": opcode, "raw_read_count": count_value,
                          "callback_invocations": read_indices[original]})

    # The command callback's nonzero return reports an input error without
    # subtracting the clamped byte count. Invalid opcodes report after the
    # cursor decrement. Exercise both diagnostic routing modes.
    error_cases = []
    for mode in (0, 1):
        for status in (1, 0xFFFFFFFF):
            for count_value in (7, 0x9000):
                error_cases.append({"kind": "read_status", "mode": mode,
                                    "status": status, "count": count_value,
                                    "opcode": 0})
        for opcode in (0x14, 0x7F, 0xFF):
            for count_value in (7, 0x9000):
                error_cases.append({"kind": "bad_opcode", "mode": mode,
                                    "status": 0, "count": count_value,
                                    "opcode": opcode})

    for index, scenario in enumerate(error_cases):
        state = bytearray(rng.randrange(256) for _ in range(0x800))
        struct.pack_into(">I", state, 0x6D0, scenario["mode"])
        struct.pack_into(">I", state, 0x6BC, 0xC0010000 | index)
        status_flag = 0xFA110000 | index
        for machine in machines:
            machine.cpu.mem_write(READER, bytes(state))
            machine.cpu.mem_write(READER + 0x69C,
                                  struct.pack(">I", READ_COUNT_CALLBACK))
            machine.cpu.mem_write(READER + 0x6A0,
                                  struct.pack(">I", READ_COMMAND_CALLBACK))
            machine.cpu.mem_write(0x80183A4C, struct.pack(">I", status_flag))
            logs[machine].clear()
            read_indices[machine] = 0
            read_sequences[machine] = [scenario["count"]]
            opcodes[machine] = scenario["opcode"]
            command_status[machine] = scenario["status"]

        invoke(original)
        invoke(candidate)
        if logs[original] != logs[candidate]:
            raise AssertionError({"scenario": scenario,
                                  "original_calls": logs[original],
                                  "candidate_calls": logs[candidate]})
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_1) != STACK or \
                    machine.cpu.reg_read(UC_PPC_REG_31) != READER:
                raise AssertionError({"scenario": scenario,
                                      "error": "stack or context register mismatch"})
        for address, size, label in ((READER, 0x800, "reader state"),
                                     (0x80183A4C, 4, "dispatch flag")):
            expected = bytes(original.cpu.mem_read(address, size))
            actual = bytes(candidate.cpu.mem_read(address, size))
            if expected != actual:
                offset = next(i for i, (a, b) in enumerate(zip(expected, actual)) if a != b)
                raise AssertionError({"scenario": scenario, "area": label,
                                      "offset": hex(offset),
                                      "original": expected[offset],
                                      "candidate": actual[offset]})
        cases.append({"scenario": scenario, "calls": logs[original]})

    source_paths = ["research/audio_stream_helpers_candidates.cpp",
                    "research/audio_copy_adapter_candidates.cpp",
                    "research/audio_stream_helpers_candidates.ld",
        "tools/verify_audio_reader_empty_opcode_path.py",
                    "tools/ppc_harness.py", "tools/dol.py",
                    "tools/local/research-config.json", "baserom.dol"]
    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "candidate_symbol": SYMBOL,
        "candidate_address": candidate.symbols[SYMBOL],
        "original_entry": ORIGINAL_ENTRY,
        "endpoint": DISPATCH_JOIN,
        "cases": len(cases),
        "path_only": True,
        "function_inventory_credit": False,
        "byte_coverage_credit": 0,
        "scope": "Compares successful parser iterations for all five empty handlers (opcodes 0, 7, 9, 10, 13), nonzero command-reader status paths, and invalid opcodes 0x14/0x7F/0xFF. Exercises zero-count retry, the 0x8008 clamp, cursor subtraction behavior, and both diagnostic routes (OSReport when mode flag is zero; func_8007DE68 otherwise). Compares callback/error call order and arguments, full reader state, dispatch flag, r1 and r31. Callbacks and diagnostic outputs are paired doubles; loop continuation after 0x8007D63C remains outside scope.",
        "dependency_doubles": {hex(READ_COUNT_CALLBACK): "count-read callback",
                               hex(READ_COMMAND_CALLBACK): "command-read callback"},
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
