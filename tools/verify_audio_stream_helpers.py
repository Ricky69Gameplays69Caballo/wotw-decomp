"""Differential checks for the audio command string and payload forwarding entries."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6,
                               UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, compile_cpp, load_default_tools

CONTEXT = 0x80150000
PAYLOAD = 0x80152000
TEXT = 0x80153000
CALLBACK = 0x81F00000
EXCEPTION_CALLBACK = 0x81F01000
OS_EXCEPTION_ROUTINE = 0x80080674
READER = 0x801E4B20
OS_CONTEXT = 0x80160000
INSTRUCTION_FIXTURE = 0x80170000
REPORT = ROOT / "build/research/audio-stream-helpers-verification.json"
FUNCTIONS = {
    "func_8007DE68": (0x8007DE68, None),
    "func_8007DE8C": (0x8007DE8C, None),
    "func_8007D120": (0x8007D120, "gpr"),
    "func_8007D198": (0x8007D198, "gpr"),
    "func_8007D1A8": (0x8007D1A8, None),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def execute(machine, symbol, context, r3=0, r4=0, r5=0, r31_value=None):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_31, context if r31_value is None else r31_value)
    cpu.reg_write(UC_PPC_REG_3, r3)
    cpu.reg_write(UC_PPC_REG_4, r4)
    cpu.reg_write(UC_PPC_REG_5, r5)
    cpu.reg_write(UC_PPC_REG_6, 0xA5A5A5A5)
    machine.cpu.emu_start(machine.symbols[symbol], STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{symbol} did not return")
    return cpu.reg_read(UC_PPC_REG_3)
    return cpu.reg_read(UC_PPC_REG_3)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified", "reason": "run in progress"}, indent=2) + "\n")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "audio_stream_helpers_candidates",
                         extra_sources=(ROOT / "research/audio_copy_adapter_candidates.cpp",))
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    for machine in (original, candidate):
        machine.cpu.mem_write(CALLBACK, bytes.fromhex("4E800020"))
        machine.cpu.mem_write(EXCEPTION_CALLBACK, bytes.fromhex("4E800020"))
    logs = {original: [], candidate: []}
    for machine in (original, candidate):
        def callback(cpu, address, size, user_data, log=logs[machine]):
            # r3/r4 are the callback's defined command-buffer and byte-count
            # arguments; r5/r6 retain scratch values in the original routine.
            log.append(tuple(cpu.reg_read(reg) for reg in (UC_PPC_REG_3, UC_PPC_REG_4)))
        machine.cpu.hook_add(UC_HOOK_CODE, callback, begin=CALLBACK, end=CALLBACK)

    exception_logs = {original: [], candidate: []}
    callback_result = {"value": 0}
    for machine in (original, candidate):
        def exception_dependency(cpu, address, size, user_data,
                                log=exception_logs[machine], result=callback_result):
            if address == EXCEPTION_CALLBACK:
                log.append(("exception_callback", cpu.reg_read(UC_PPC_REG_3)))
                cpu.reg_write(UC_PPC_REG_3, result["value"])
            else:
                log.append(("secondary_handler", cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        for address in (EXCEPTION_CALLBACK, OS_EXCEPTION_ROUTINE):
            machine.cpu.hook_add(UC_HOOK_CODE, exception_dependency,
                                 begin=address, end=address)

    rng = random.Random(0x7DE68)
    cases = []
    lengths = [0, 1, 2, 3, 4, 5, 7, 8, 12, 15, 16, 31, 64, 255]
    # Sweep aligned/unaligned source addresses and string lengths. Include a
    # randomized tail so the copy path is checked against varied byte values.
    for index, length in enumerate(lengths):
        for misalignment in range(4):
            text_addr = TEXT + misalignment
            payload_addr = PAYLOAD + misalignment
            payload = bytes(rng.randrange(256) for _ in range(max(length, 1) + 8))
            text = payload[:length] + b"\0" + bytes(rng.randrange(256) for _ in range(8))
            initial = bytes(rng.randrange(256) for _ in range(0x900))
            for machine in (original, candidate):
                machine.cpu.mem_write(CONTEXT, initial)
                machine.cpu.mem_write(CONTEXT + 0x6A4, struct.pack(">I", CALLBACK))
                machine.cpu.mem_write(payload_addr, payload)
                machine.cpu.mem_write(text_addr, text)
            logs[original].clear(); logs[candidate].clear()
            execute(original, "func_8007DE68", CONTEXT, r3=text_addr)
            execute(candidate, "func_8007DE68", CONTEXT, r3=text_addr)
            if logs[original] != logs[candidate]:
                raise AssertionError({"entry": "cstring", "length": length,
                                      "misalignment": misalignment,
                                      "original": logs[original], "candidate": logs[candidate]})
            if len(logs[original]) != 1:
                raise AssertionError("string entry must invoke the command callback once")
            for machine in (original, candidate):
                if machine.cpu.reg_read(UC_PPC_REG_1) != STACK:
                    raise AssertionError("stack pointer not restored")
                if machine.cpu.reg_read(UC_PPC_REG_31) != CONTEXT:
                    raise AssertionError("r31 context register not preserved")
            old = bytes(original.cpu.mem_read(CONTEXT, 0x900))
            new = bytes(candidate.cpu.mem_read(CONTEXT, 0x900))
            if old != new:
                offset = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
                raise AssertionError({"entry": "cstring", "length": length,
                                      "misalignment": misalignment, "offset": hex(offset),
                                      "old": old[offset], "new": new[offset]})
            cases.append({"entry": "func_8007DE68", "length": length,
                          "misalignment": misalignment, "callback_count": len(logs[original])})

            for machine in (original, candidate):
                machine.cpu.mem_write(CONTEXT, initial)
                machine.cpu.mem_write(CONTEXT + 0x6A4, struct.pack(">I", CALLBACK))
                machine.cpu.mem_write(payload_addr, payload)
            logs[original].clear(); logs[candidate].clear()
            # This entry consumes r4=payload and r5=length while context stays
            # in r31, matching all in-game call sites.
            execute(original, "func_8007DE8C", CONTEXT, r3=0xDEAD,
                    r4=payload_addr, r5=length)
            execute(candidate, "func_8007DE8C", CONTEXT, r3=0xDEAD,
                    r4=payload_addr, r5=length)
            if logs[original] != logs[candidate]:
                raise AssertionError({"entry": "payload", "length": length,
                                      "misalignment": misalignment,
                                      "original": logs[original], "candidate": logs[candidate]})
            if len(logs[original]) != 1:
                raise AssertionError("payload entry must invoke the command callback once")
            for machine in (original, candidate):
                if machine.cpu.reg_read(UC_PPC_REG_1) != STACK:
                    raise AssertionError("payload entry stack pointer not restored")
                if machine.cpu.reg_read(UC_PPC_REG_31) != CONTEXT:
                    raise AssertionError("payload entry r31 context not preserved")
            old = bytes(original.cpu.mem_read(CONTEXT, 0x900))
            new = bytes(candidate.cpu.mem_read(CONTEXT, 0x900))
            if old != new:
                offset = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
                raise AssertionError({"entry": "payload", "length": length,
                                      "misalignment": misalignment, "offset": hex(offset),
                                      "old": old[offset], "new": new[offset]})
            cases.append({"entry": "func_8007DE8C", "length": length,
                          "misalignment": misalignment, "callback_count": len(logs[original])})

    # In-game callers pass buffers within the reader object. Exercise the
    # overlapping forward-copy behavior of func_8007D120 as well.
    for length in (0, 1, 47, 48, 64, 128, 256):
        initial = bytearray(rng.randrange(256) for _ in range(0x900))
        payload_addr = CONTEXT + 0x6D9
        initial[0x6D9:0x6D9 + length] = bytes(rng.randrange(256) for _ in range(length))
        for machine in (original, candidate):
            machine.cpu.mem_write(CONTEXT, bytes(initial))
            machine.cpu.mem_write(CONTEXT + 0x6A4, struct.pack(">I", CALLBACK))
        logs[original].clear(); logs[candidate].clear()
        execute(original, "func_8007DE8C", CONTEXT, r3=0xDEAD,
                r4=payload_addr, r5=length)
        execute(candidate, "func_8007DE8C", CONTEXT, r3=0xDEAD,
                r4=payload_addr, r5=length)
        if logs[original] != logs[candidate] or len(logs[original]) != 1:
            raise AssertionError({"entry": "overlap", "length": length,
                                  "original": logs[original], "candidate": logs[candidate]})
        old = bytes(original.cpu.mem_read(CONTEXT, 0x900))
        new = bytes(candidate.cpu.mem_read(CONTEXT, 0x900))
        if old != new:
            offset = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
            raise AssertionError({"entry": "overlap", "length": length,
                                  "offset": hex(offset), "old": old[offset], "new": new[offset]})
        cases.append({"entry": "func_8007DE8C_overlap", "length": length,
                      "callback_count": 1})

    # Verify the recovered copy primitive independently across all pointer
    # alignments, including overlaps in both directions and its zero-byte edge.
    copy_lengths = (0, 1, 2, 3, 4, 5, 7, 8, 12, 15, 16, 31, 64, 255)
    DEST = 0x80154000
    SOURCE = 0x80155000
    for length in copy_lengths:
        for dst_misalign in range(4):
            for src_misalign in range(4):
                dst = DEST + dst_misalign
                src = SOURCE + src_misalign
                initial_context = bytes(rng.randrange(256) for _ in range(0x900))
                initial_dst = bytes(rng.randrange(256) for _ in range(0x220))
                initial_src = bytes(rng.randrange(256) for _ in range(0x220))
                for machine in (original, candidate):
                    machine.cpu.mem_write(CONTEXT, initial_context)
                    machine.cpu.mem_write(DEST, initial_dst)
                    machine.cpu.mem_write(SOURCE, initial_src)
                ret_old = execute(original, "func_8007D120", CONTEXT,
                                  r3=dst, r4=src, r5=length)
                ret_new = execute(candidate, "func_8007D120", CONTEXT,
                                  r3=dst, r4=src, r5=length)
                if ret_old != ret_new or ret_old != 1:
                    raise AssertionError({"entry": "copy", "length": length,
                                          "dst_misalign": dst_misalign,
                                          "src_misalign": src_misalign,
                                          "original_return": ret_old,
                                          "candidate_return": ret_new})
                for machine in (original, candidate):
                    if machine.cpu.reg_read(UC_PPC_REG_1) != STACK:
                        raise AssertionError("copy stack pointer not restored")
                    if machine.cpu.reg_read(UC_PPC_REG_31) != CONTEXT:
                        raise AssertionError("copy r31 context not preserved")
                for address, size, label in ((CONTEXT, 0x900, "reader context"),
                                             (DEST, 0x220, "destination"),
                                             (SOURCE, 0x220, "source")):
                    old = bytes(original.cpu.mem_read(address, size))
                    new = bytes(candidate.cpu.mem_read(address, size))
                    if old != new:
                        offset = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
                        raise AssertionError({"entry": "copy", "length": length,
                                              "dst_misalign": dst_misalign,
                                              "src_misalign": src_misalign,
                                              "area": label, "offset": hex(offset),
                                              "old": old[offset], "new": new[offset]})
                cases.append({"entry": "func_8007D120", "length": length,
                              "dst_misalign": dst_misalign,
                              "src_misalign": src_misalign})

    for dst_off, src_off, length in ((0x810, 0x800, 0), (0x810, 0x800, 64),
                                      (0x810, 0x800, 256), (0x800, 0x810, 64),
                                      (0x800, 0x810, 256)):
        initial_context = bytes(rng.randrange(256) for _ in range(0x1000))
        for machine in (original, candidate):
            machine.cpu.mem_write(CONTEXT, initial_context)
        ret_old = execute(original, "func_8007D120", CONTEXT,
                          r3=CONTEXT + dst_off, r4=CONTEXT + src_off, r5=length)
        ret_new = execute(candidate, "func_8007D120", CONTEXT,
                          r3=CONTEXT + dst_off, r4=CONTEXT + src_off, r5=length)
        if ret_old != ret_new or ret_old != 1:
            raise AssertionError("overlap copy return mismatch")
        old = bytes(original.cpu.mem_read(CONTEXT, 0x1000))
        new = bytes(candidate.cpu.mem_read(CONTEXT, 0x1000))
        if old != new:
            offset = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
            raise AssertionError({"entry": "copy_overlap", "length": length,
                                  "offset": hex(offset), "old": old[offset],
                                  "new": new[offset]})
        cases.append({"entry": "func_8007D120_overlap", "length": length,
                      "dst_offset": dst_off, "src_offset": src_off})

    for initial_flag in (0, 1, 0x12345678, 0xFFFFFFFF):
        initial_context = bytearray(rng.randrange(256) for _ in range(0x900))
        struct.pack_into(">I", initial_context, 0x6EC, initial_flag)
        for machine in (original, candidate):
            machine.cpu.mem_write(CONTEXT, bytes(initial_context))
        ret_old = execute(original, "func_8007D198", CONTEXT)
        ret_new = execute(candidate, "func_8007D198", CONTEXT)
        if ret_old != ret_new or ret_old != 0:
            raise AssertionError("copy failure entry return mismatch")
        old = bytes(original.cpu.mem_read(CONTEXT, 0x900))
        new = bytes(candidate.cpu.mem_read(CONTEXT, 0x900))
        if old != new:
            offset = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
            raise AssertionError({"entry": "copy_failure", "offset": hex(offset),
                                  "old": old[offset], "new": new[offset]})
        cases.append({"entry": "func_8007D198", "initial_flag": initial_flag})

    exception_scenarios = []
    for gate in (1, 0xFFFFFFFF):
        exception_scenarios.append({"gate": gate, "secondary": 0, "mode": 2,
                                    "callback_result": 1, "pc": INSTRUCTION_FIXTURE,
                                    "instruction": 0x60000000})
    for secondary in (1, 4, 5):
        exception_scenarios.append({"gate": 0, "secondary": secondary, "mode": 1,
                                    "callback_result": 1, "pc": INSTRUCTION_FIXTURE,
                                    "instruction": 0x60000000})
    for mode in (2, 3):
        exception_scenarios.append({"gate": 0, "secondary": 0, "mode": mode,
                                    "callback_result": 0, "pc": INSTRUCTION_FIXTURE,
                                    "instruction": 0x60000000})
    for mode in (0, 1, 4, 7):
        for callback_value in (0, 1):
            exception_scenarios.append({"gate": 0, "secondary": 0, "mode": mode,
                                        "callback_result": callback_value,
                                        "pc": INSTRUCTION_FIXTURE,
                                        "instruction": 0x60000000})
    for rd in (0, 1, 7, 15, 31):
        exception_scenarios.append({"gate": 0, "secondary": 0, "mode": 2,
                                    "callback_result": 1, "pc": INSTRUCTION_FIXTURE,
                                    "instruction": 0x7C0000A6 | (rd << 21)})
    for pc in (0x8008B05C, 0x8008B060, 0x8008B064, 0x8008B068,
               0x8008B06C, 0x8008B070):
        exception_scenarios.append({"gate": 0, "secondary": 0, "mode": 3,
                                    "callback_result": 1, "pc": pc,
                                    "instruction": 0x60000000})

    for index, scenario in enumerate(exception_scenarios):
        reader_state = bytearray(rng.randrange(256) for _ in range(0x800))
        struct.pack_into(">I", reader_state, 0x69C, EXCEPTION_CALLBACK)
        struct.pack_into(">I", reader_state, 0x6CC, scenario["mode"])
        struct.pack_into(">I", reader_state, 0x6BC, 0xA5000000 | index)
        struct.pack_into(">I", reader_state, 0x6C0, 0x5A000000 | index)
        struct.pack_into(">I", reader_state, 0x6C4, 0x3C000000 | index)
        os_context = bytearray(rng.randrange(256) for _ in range(0x220))
        struct.pack_into(">I", os_context, 0x198, scenario["pc"])
        struct.pack_into(">I", os_context, 0x19C, 0x12340000 | index)
        for machine in (original, candidate):
            machine.cpu.mem_write(READER, bytes(reader_state))
            machine.cpu.mem_write(OS_CONTEXT, bytes(os_context))
            machine.cpu.mem_write(0x80183A30, struct.pack(">I", scenario["gate"]))
            machine.cpu.mem_write(0x80183CF0, struct.pack(">I", scenario["secondary"]))
            machine.cpu.mem_write(scenario["pc"], struct.pack(">I", scenario["instruction"]))
        callback_result["value"] = scenario["callback_result"]
        exception_logs[original].clear(); exception_logs[candidate].clear()
        execute(original, "func_8007D1A8", 0xDEAD0000 + index,
                r3=0xCAF00000 + index, r4=OS_CONTEXT, r31_value=0xDEADBEEF)
        execute(candidate, "func_8007D1A8", 0xDEAD0000 + index,
                r3=0xCAF00000 + index, r4=OS_CONTEXT, r31_value=0xDEADBEEF)
        if exception_logs[original] != exception_logs[candidate]:
            raise AssertionError({"entry": "exception", "scenario": scenario,
                                  "original_calls": exception_logs[original],
                                  "candidate_calls": exception_logs[candidate]})
        for machine in (original, candidate):
            if machine.cpu.reg_read(UC_PPC_REG_1) != STACK:
                raise AssertionError("exception callback stack pointer not restored")
            if machine.cpu.reg_read(UC_PPC_REG_31) != 0xDEADBEEF:
                raise AssertionError("exception callback r31 not restored")
        for address, size, label in ((OS_CONTEXT, 0x220, "OSContext"),
                                     (READER, 0x800, "audio reader"),
                                     (0x80183A30, 8, "exception gates")):
            old = bytes(original.cpu.mem_read(address, size))
            new = bytes(candidate.cpu.mem_read(address, size))
            if old != new:
                offset = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
                raise AssertionError({"entry": "exception", "scenario": scenario,
                                      "area": label, "offset": hex(offset),
                                      "old": old[offset], "new": new[offset]})
        cases.append({"entry": "func_8007D1A8", **scenario,
                      "dependencies": len(exception_logs[original])})

    source_paths = ["research/audio_stream_helpers_candidates.cpp",
                    "research/audio_copy_adapter_candidates.cpp",
                    "research/audio_stream_helpers_candidates.ld",
                    "tools/verify_audio_stream_helpers.py", "tools/ppc_harness.py",
                    "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "per_function": {"func_8007DE68": len(lengths) * 4,
                         "func_8007DE8C": len(lengths) * 4 + 7,
                         "func_8007D120": len(copy_lengths) * 16 + 5,
                         "func_8007D198": 4,
                         "func_8007D1A8": len(exception_scenarios)},
        "per_function_addresses": {"func_8007DE68": 0x8007DE68,
                                   "func_8007DE8C": 0x8007DE8C,
                                   "func_8007D120": 0x8007D120,
                                   "func_8007D198": 0x8007D198,
                                   "func_8007D1A8": 0x8007D1A8},
        "scope": "Differential execution checks audio string scanning, payload framing and callback, the standalone copy primitive across pointer alignments and overlapping ranges (including its zero-length iteration), the failure return, and the audio OSContext callback across global gates, mode callbacks, mfspr instruction matching and PC-range correction. It compares affected memory, dependency order/arguments, r31 and stack restoration. External callback and func_80080674 are paired logging doubles.",
        "dependency_doubles": {hex(CALLBACK): "audio command callback logger",
                               hex(EXCEPTION_CALLBACK): "OSContext callback logger",
                               hex(OS_EXCEPTION_ROUTINE): "secondary handler logger"},
        "source_sha256": {p: sha(ROOT / p) for p in source_paths},
        "elf_path": "build/research/audio_stream_helpers_candidates.elf",
        "elf_sha256": sha(elf), "cases_detail": cases,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
