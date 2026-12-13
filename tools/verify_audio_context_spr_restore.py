"""Verify func_8007DECC restores all saved non-GPR PowerPC state."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
                               UC_PPC_REG_CTR, UC_PPC_REG_XER)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

READER = 0x801E4B20
ENTRY = 0x8007DECC
SYMBOL = "func_8007DECC"
REPORT = ROOT / "build/research/audio-context-spr-restore-verification.json"
FUNCTIONS = {SYMBOL: (ENTRY, None)}
EXPECTED_SPRS = (0x398, 0x3F1, 0x3F0, 0x3F5, 9, 1, 0x1A, 0x1B)
CONTEXT_OFFSETS = (0x390, 0x388, 0x380, 0x450, 0x350, 0x348, 0x370, 0x378)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def decode_mtspr(instruction):
    if (instruction >> 26) != 31 or ((instruction >> 1) & 0x3FF) != 467:
        return None
    source = (instruction >> 21) & 31
    spr = ((instruction >> 16) & 31) | (((instruction >> 11) & 31) << 5)
    return source, spr


def reset(machine):
    cpu = machine.cpu
    for register in range(32):
        cpu.reg_write(UC_PPC_REG_0 + register, 0)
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
    traces = {machine: [] for machine in machines}
    for machine in machines:
        def trace(cpu, address, size, data, target=machine):
            instruction = struct.unpack(">I", cpu.mem_read(address, 4))[0]
            decoded = decode_mtspr(instruction)
            if decoded:
                source, spr = decoded
                traces[target].append((spr, cpu.reg_read(UC_PPC_REG_0 + source)))
        start = ENTRY if machine is original else machine.symbols[SYMBOL]
        machine.cpu.hook_add(UC_HOOK_CODE, trace, begin=start, end=start + 0x4000)

    rng = random.Random(0xDECC)
    cases = []
    for case_index in range(16):
        initial = bytearray(rng.randrange(256) for _ in range(0x800))
        values = [rng.getrandbits(32) for _ in CONTEXT_OFFSETS]
        for offset, value in zip(CONTEXT_OFFSETS, values):
            initial[offset:offset + 4] = struct.pack(">I", value)
        for machine in machines:
            machine.cpu.mem_write(READER, bytes(initial))
            reset(machine)
            traces[machine].clear()
        original.cpu.emu_start(ENTRY, STOP, count=20000)
        candidate.cpu.emu_start(candidate.symbols[SYMBOL], STOP, count=20000)
        expected = list(zip(EXPECTED_SPRS, values))
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError("context helper did not return")
            if machine.cpu.reg_read(UC_PPC_REG_1) != STACK or machine.cpu.reg_read(UC_PPC_REG_31) != READER:
                raise AssertionError("stack/r31 changed")
            if bytes(machine.cpu.mem_read(READER, 0x800)) != bytes(initial):
                raise AssertionError("context helper unexpectedly modified the saved context")
            actual = traces[machine]
            if actual != expected:
                raise AssertionError({"case": case_index, "side": "original" if machine is original else "candidate",
                                      "expected": [(hex(s), hex(v)) for s, v in expected],
                                      "actual": [(hex(s), hex(v)) for s, v in actual]})
        if original.cpu.reg_read(UC_PPC_REG_CTR) != candidate.cpu.reg_read(UC_PPC_REG_CTR):
            raise AssertionError("CTR state differs")
        if original.cpu.reg_read(UC_PPC_REG_XER) != candidate.cpu.reg_read(UC_PPC_REG_XER):
            raise AssertionError("XER state differs")
        cases.append({"case": case_index, "spr_writes": [[hex(s), hex(v)] for s, v in expected]})

    paths = ["research/audio_stream_helpers_candidates.cpp", "research/audio_copy_adapter_candidates.cpp",
             "research/audio_stream_helpers_candidates.ld", "tools/verify_audio_context_spr_restore.py",
             "tools/ppc_harness.py", "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "candidate_symbol": SYMBOL,
              "candidate_address": candidate.symbols[SYMBOL], "original_entry": ENTRY,
              "cases": len(cases), "calls_compared": {SYMBOL: len(cases)},
              "per_function_addresses": {SYMBOL: ENTRY},
              "scope": "Whole-function comparison of all eight mtspr/mtctr/mtxer state writes, their values and order, unchanged context memory, stack, r31, CTR and XER over 16 randomized contexts.",
              "elf_path": "build/research/audio_stream_helpers_candidates.elf",
              "elf_sha256": sha(elf), "source_sha256": {p: sha(ROOT / p) for p in paths},
              "cases_detail": cases}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    run()
