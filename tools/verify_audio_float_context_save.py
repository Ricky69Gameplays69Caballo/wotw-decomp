"""Compare func_8007EC8C's complete floating-point context save helper."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC, UC_PPC_REG_CR, UC_PPC_REG_CTR,
                               UC_PPC_REG_XER, UC_PPC_REG_FPR0, UC_PPC_REG_FPSCR)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

ENTRY, END = 0x8007EC8C, 0x8007EDB8
CONTEXT, SYMBOL = 0x801E4B20, "AudioReaderFloatContextSavePath"
FUNCTIONS = {SYMBOL: (ENTRY, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def decode_mfspr(instruction):
    if (instruction >> 26) != 31 or ((instruction >> 1) & 0x3FF) != 339:
        return None
    return ((instruction >> 16) & 31) | (((instruction >> 11) & 31) << 5), (instruction >> 21) & 31


def run():
    report_path = ROOT / "build/research/audio-float-context-save-verification.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "audio_stream_helpers_candidates",
                         extra_sources=(ROOT / "research/audio_copy_adapter_candidates.cpp",))
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    machines = (original, candidate)
    hid2_inputs = {m: 0 for m in machines}
    paired_stores = {m: [] for m in machines}
    for machine in machines:
        def emulate_gekko(cpu, address, size, data, target=machine):
            instruction = struct.unpack(">I", cpu.mem_read(address, 4))[0]
            decoded = decode_mfspr(instruction)
            if decoded and decoded[0] == 0x398:
                cpu.reg_write(UC_PPC_REG_0 + decoded[1], hid2_inputs[target])
                cpu.reg_write(UC_PPC_REG_PC, address + 4)
            elif (instruction >> 26) == 60:  # Gekko psq_st, W=0, float elements.
                source = (instruction >> 21) & 31
                base_reg = (instruction >> 16) & 31
                displacement = instruction & 0xFFF
                if displacement & 0x800:
                    displacement -= 0x1000
                effective = (cpu.reg_read(UC_PPC_REG_0 + base_reg) + displacement) & 0xFFFFFFFF
                value = cpu.reg_read(UC_PPC_REG_FPR0 + source) & 0xFFFFFFFFFFFFFFFF
                cpu.mem_write(effective, struct.pack(">Q", value))
                paired_stores[target].append((effective - CONTEXT, source))
                cpu.reg_write(UC_PPC_REG_PC, address + 4)
        machine.cpu.hook_add(UC_HOOK_CODE, emulate_gekko,
                             begin=ENTRY, end=END if machine is original else 0x810FFFFF)

    rng = random.Random(0xEC8C)
    details = []
    for case_index in range(12):
        hid2 = (0, 0x20000000, 0x1FFFFFFF, 0xA0000000)[case_index % 4]
        initial = bytearray(rng.randrange(256) for _ in range(0x300))
        initial[0x1A2:0x1A4] = struct.pack(">H", rng.randrange(0x10000))
        initial[0x90:0x194] = bytes(0x104)
        for machine in machines:
            cpu = machine.cpu
            cpu.mem_write(CONTEXT, bytes(initial))
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, (0x11111111 * (register + case_index + 1)) & 0xFFFFFFFF)
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_3, CONTEXT)
            cpu.reg_write(UC_PPC_REG_31, 0x80200000)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_CR, 0x13579BDF)
            cpu.reg_write(UC_PPC_REG_CTR, 0x2468ACE0)
            cpu.reg_write(UC_PPC_REG_XER, 0x10203040)
            cpu.reg_write(UC_PPC_REG_FPSCR, (case_index * 0x20000) & 0xFFFFFFFF)
            for fpr in range(32):
                first = (0x3E800000 + ((fpr + case_index) & 0x3FFFF)) & 0x7F7FFFFF
                second = (0xBF000000 + ((fpr * 13 + case_index) & 0x3FFFF)) & 0xFF7FFFFF
                raw = struct.pack(">II", first, second)
                cpu.reg_write(UC_PPC_REG_FPR0 + fpr, int.from_bytes(raw, "big"))
            hid2_inputs[machine] = hid2
            paired_stores[machine].clear()

        original.cpu.emu_start(ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[SYMBOL], STOP, count=10000)
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"case": case_index, "side": "candidate" if machine is candidate else "original", "pc": hex(machine.cpu.reg_read(UC_PPC_REG_PC))})
        if original.cpu.mem_read(CONTEXT, 0x300) != candidate.cpu.mem_read(CONTEXT, 0x300):
            raise AssertionError({"case": case_index, "memory": "context mismatch"})
        for register in (UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_31, UC_PPC_REG_LR,
                         UC_PPC_REG_MSR, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER,
                         UC_PPC_REG_FPSCR):
            a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
            if a != b:
                raise AssertionError({"case": case_index, "register": register, "original": hex(a), "candidate": hex(b)})
        for fpr in range(32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"case": case_index, "fpr": fpr})
        if paired_stores[original] != paired_stores[candidate]:
            raise AssertionError({"case": case_index, "paired_store_trace": "mismatch"})
        details.append({"case": case_index, "hid2": hex(hid2),
                        "paired_single_stores": len(paired_stores[original]),
                        "saved_flag": hex(struct.unpack(">H", original.cpu.mem_read(CONTEXT + 0x1A2, 2))[0]),
                        "fpscr_saved": original.cpu.mem_read(CONTEXT + 0x190, 8).hex()})

    inputs = ["research/audio_stream_helpers_candidates.cpp", "research/audio_copy_adapter_candidates.cpp",
              "research/audio_stream_helpers_candidates.ld", "tools/verify_audio_float_context_save.py",
              "tools/ppc_harness.py", "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "candidate_symbol": SYMBOL,
              "candidate_address": candidate.symbols[SYMBOL], "original_entry": ENTRY, "original_end": END,
              "cases": len(details), "cases_detail": details, "path_only": True,
              "function_inventory_credit": False, "byte_coverage_credit": 0,
              "scope": "Compares the complete func_8007EC8C helper, including saved object flag, FPR0-31 and FPSCR stores, HID2 gate, and paired-single context stores. Unicorn does not retain HID2 SPR 0x398 or implement Gekko psq_st; the verifier supplies HID2 and models W=0 float stores as the raw 8-byte paired FPR value.",
              "emulator_shims": {"HID2 SPR 0x398": "supplies per-case HID2 because Unicorn does not retain this Gekko SPR",
                                 "Gekko psq_st": "models each W=0 float-element store using the raw 64-bit paired FPR value and skips the unsupported opcode"},
              "source_sha256": {p: sha(ROOT / p) for p in inputs},
              "elf_path": "build/research/audio_stream_helpers_candidates.elf", "elf_sha256": sha(elf)}
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(details), "report": str(report_path)}, indent=2))


if __name__ == "__main__":
    run()
