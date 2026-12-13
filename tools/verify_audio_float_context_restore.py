"""Compare func_8007EB64's complete floating-point context restore helper."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC, UC_PPC_REG_CR, UC_PPC_REG_CTR,
                               UC_PPC_REG_XER, UC_PPC_REG_FPR0, UC_PPC_REG_FPSCR)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

ENTRY, END = 0x8007EB64, 0x8007EC8C
CONTEXT, SYMBOL = 0x801E4B20, "AudioReaderFloatContextRestorePath"
FUNCTIONS = {SYMBOL: (ENTRY, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def decode_mfspr(instruction):
    if (instruction >> 26) != 31 or ((instruction >> 1) & 0x3FF) != 339:
        return None
    return ((instruction >> 16) & 31) | (((instruction >> 11) & 31) << 5), (instruction >> 21) & 31


def run():
    report_path = ROOT / "build/research/audio-float-context-restore-verification.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "audio_stream_helpers_candidates",
                         extra_sources=(ROOT / "research/audio_copy_adapter_candidates.cpp",))
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    machines = (original, candidate)
    reads = {m: [] for m in machines}
    hid2_inputs = {m: 0 for m in machines}
    psq_reads = {m: [] for m in machines}
    trace_addresses = {m: [] for m in machines}
    for machine in machines:
        def trace_read(cpu, access, address, size, value, data, target=machine):
            if CONTEXT <= address < CONTEXT + 0x300:
                reads[target].append((address - CONTEXT, size))
        machine.cpu.hook_add(UC_HOOK_MEM_READ, trace_read)
        def emulate_gekko(cpu, address, size, data, target=machine):
            trace_addresses[target].append(address)
            instruction = struct.unpack(">I", cpu.mem_read(address, 4))[0]
            decoded = decode_mfspr(instruction)
            if decoded and decoded[0] == 0x398:
                cpu.reg_write(UC_PPC_REG_0 + decoded[1], hid2_inputs[target])
                cpu.reg_write(UC_PPC_REG_PC, address + 4)
            elif (instruction >> 26) == 56:  # Gekko psq_l; W=0, values are reloaded by lfd below.
                base_reg = (instruction >> 16) & 31
                displacement = instruction & 0xFFF
                if displacement & 0x800:
                    displacement -= 0x1000
                effective = (cpu.reg_read(UC_PPC_REG_0 + base_reg) + displacement) & 0xFFFFFFFF
                cpu.mem_read(effective, 8)
                reads[target].append((effective - CONTEXT, 8))
                psq_reads[target].append(effective - CONTEXT)
                cpu.reg_write(UC_PPC_REG_PC, address + 4)
        machine.cpu.hook_add(UC_HOOK_CODE, emulate_gekko,
                             begin=ENTRY, end=END if machine is original else 0x810FFFFF)
        if machine is original:
            def stop_end(cpu, address, size, data):
                cpu.reg_write(UC_PPC_REG_PC, STOP)
            machine.cpu.hook_add(UC_HOOK_CODE, stop_end, begin=END, end=END)

    rng = random.Random(0xEB64)
    details = []
    for case_index in range(16):
        flag = (0, 1, 0xA500, 0xFFFF)[case_index % 4]
        hid2 = (0, 0x20000000, 0x1FFFFFFF, 0xA0000000)[(case_index // 4) % 4]
        initial = bytearray(rng.randrange(256) for _ in range(0x300))
        initial[0x1A2:0x1A4] = struct.pack(">H", flag)
        initial[0x190:0x198] = bytes(8)
        initial_fprs = [rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            cpu.mem_write(CONTEXT, bytes(initial))
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, (0x01020304 * (register + case_index + 1)) & 0xFFFFFFFF)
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
                cpu.reg_write(UC_PPC_REG_FPR0 + fpr, initial_fprs[fpr])
            hid2_inputs[machine] = hid2
            reads[machine].clear()
            psq_reads[machine].clear()

        try:
            original.cpu.emu_start(ENTRY, STOP, count=10000)
        except Exception as error:
            raise RuntimeError({"case": case_index, "side": "original", "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC)), "trace": [hex(x) for x in trace_addresses[original][-12:]], "error": str(error)}) from error
        try:
            candidate.cpu.emu_start(candidate.symbols[SYMBOL], STOP, count=10000)
        except Exception as error:
            raise RuntimeError({"case": case_index, "side": "candidate", "pc": hex(candidate.cpu.reg_read(UC_PPC_REG_PC)), "trace": [hex(x) for x in trace_addresses[candidate][-12:]], "error": str(error)}) from error
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"case": case_index, "side": "candidate" if machine is candidate else "original", "pc": hex(machine.cpu.reg_read(UC_PPC_REG_PC))})
        if original.cpu.mem_read(CONTEXT, 0x300) != candidate.cpu.mem_read(CONTEXT, 0x300):
            raise AssertionError({"case": case_index, "memory": "context mismatch"})
        if reads[original] != reads[candidate]:
            raise AssertionError({"case": case_index, "reads": [reads[original], reads[candidate]]})
        for register in (UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_31, UC_PPC_REG_LR,
                         UC_PPC_REG_MSR, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER,
                         UC_PPC_REG_FPSCR):
            a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
            if a != b:
                raise AssertionError({"case": case_index, "register": register, "original": hex(a), "candidate": hex(b)})
        for fpr in range(32):
            if original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr):
                raise AssertionError({"case": case_index, "fpr": fpr})
        details.append({"case": case_index, "flag": hex(flag), "hid2": hex(hid2),
                        "paired_single_reads": len(psq_reads[original]),
                        "total_context_reads": len(reads[original])})

    inputs = ["research/audio_stream_helpers_candidates.cpp", "research/audio_copy_adapter_candidates.cpp",
              "research/audio_stream_helpers_candidates.ld", "tools/verify_audio_float_context_restore.py",
              "tools/ppc_harness.py", "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "candidate_symbol": SYMBOL,
              "candidate_address": candidate.symbols[SYMBOL], "original_entry": ENTRY, "original_end": END,
              "cases": len(details), "cases_detail": details, "path_only": True,
              "function_inventory_credit": False, "byte_coverage_credit": 0,
              "scope": "Compares the complete func_8007EB64 helper: flag gate, FPSCR restore, HID2-gated paired-single accesses, all FPR0-31 restores, context reads, and final registers. Unicorn does not retain HID2 SPR 0x398 or execute Gekko psq_l; the verifier supplies HID2 and models each W=0 load's eight-byte context read. Intermediate paired FPR state is overwritten by the following 32 lfd instructions.",
              "emulator_shims": {"HID2 SPR 0x398": "supplies per-case HID2 because Unicorn does not retain this Gekko SPR",
                                 "Gekko psq_l": "models the W=0 eight-byte context read and skips the instruction; all paired FPRs are subsequently overwritten by lfd"},
              "source_sha256": {p: sha(ROOT / p) for p in inputs},
              "elf_path": "build/research/audio_stream_helpers_candidates.elf", "elf_sha256": sha(elf)}
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(details), "report": str(report_path)}, indent=2))


if __name__ == "__main__":
    run()
