"""Compare func_8007DF10's floating-point restore prefix across HID2 modes."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
                               UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER,
                               UC_PPC_REG_FPR0, UC_PPC_REG_FPSCR)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

READER = 0x801E4B20
ENTRY = 0x8007DF10
END = 0x8007E08C
SYMBOL = "AudioReaderFloatRestorePath"
REPORT = ROOT / "build/research/audio-float-restore-path-verification.json"
FUNCTIONS = {SYMBOL: (ENTRY, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def decode_mtspr(instruction):
    if (instruction >> 26) != 31 or ((instruction >> 1) & 0x3FF) != 467:
        return None
    source = (instruction >> 21) & 31
    spr = ((instruction >> 16) & 31) | (((instruction >> 11) & 31) << 5)
    return spr, source


def reset_gprs(cpu):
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
    reads = {m: [] for m in machines}
    spr_writes = {m: [] for m in machines}
    hid2_reads = {m: [] for m in machines}
    for machine in machines:
        def trace_read(cpu, access, address, size, value, data, target=machine):
            if READER <= address < READER + 0x800:
                reads[target].append((address - READER, size))
        machine.cpu.hook_add(UC_HOOK_MEM_READ, trace_read)
        start = ENTRY if machine is original else machine.symbols[SYMBOL]
        pending_hid2 = {"value": False}
        def trace_code(cpu, address, size, data, target=machine):
            instruction = struct.unpack(">I", cpu.mem_read(address, 4))[0]
            if pending_hid2["value"]:
                hid2_reads[target].append(cpu.reg_read(UC_PPC_REG_0 + 5))
                pending_hid2["value"] = False
            decoded = decode_mtspr(instruction)
            if decoded:
                spr, source = decoded
                spr_writes[target].append((spr, cpu.reg_read(UC_PPC_REG_0 + source)))
            if (instruction >> 26) == 31 and ((instruction >> 1) & 0x3FF) == 339:
                spr = ((instruction >> 16) & 31) | (((instruction >> 11) & 31) << 5)
                if spr == 0x398:
                    pending_hid2["value"] = True
                    target_reg = (instruction >> 21) & 31
                    saved_hid2 = struct.unpack(">I", cpu.mem_read(READER + 0x390, 4))[0]
                    cpu.reg_write(UC_PPC_REG_0 + target_reg, saved_hid2)
                    cpu.reg_write(UC_PPC_REG_PC, address + 4)
            if (instruction >> 26) == 56:  # Gekko psq_l is not implemented by Unicorn PPC.
                base_reg = (instruction >> 16) & 31
                displacement = instruction & 0xFFFF
                if displacement & 0x8000:
                    displacement -= 0x10000
                effective = (cpu.reg_read(UC_PPC_REG_0 + base_reg) + displacement) & 0xFFFFFFFF
                cpu.mem_read(effective, 8)  # W=0 loads both single-precision elements.
                reads[target].append((effective - READER, 8))
                cpu.reg_write(UC_PPC_REG_PC, address + 4)
        machine.cpu.hook_add(UC_HOOK_CODE, trace_code, begin=start, end=start + 0x4000)
        if machine is original:
            def stop_prefix(cpu, address, size, data):
                cpu.reg_write(UC_PPC_REG_PC, STOP)
            machine.cpu.hook_add(UC_HOOK_CODE, stop_prefix, begin=END, end=END)

    rng = random.Random(0xDF10)
    cases = []
    for case_index in range(12):
        hid2 = (0, 0x20000000, 0x1FFFFFFF, 0xA0000000)[case_index % 4]
        msr_in = (0x2000, 0x2900, 0x2800)[case_index % 3]
        initial = bytearray(rng.randrange(256) for _ in range(0x800))
        initial[0x390:0x394] = struct.pack(">I", hid2)
        initial[0x200:0x208] = bytes(8)
        for machine in machines:
            cpu = machine.cpu
            cpu.mem_write(READER, bytes(initial))
            reset_gprs(cpu)
            cpu.emu_start(0x8007DECC, STOP, count=10000)
            reset_gprs(cpu)
            cpu.reg_write(UC_PPC_REG_MSR, msr_in)
            reads[machine].clear()
            spr_writes[machine].clear()
            hid2_reads[machine].clear()
        try:
            original.cpu.emu_start(ENTRY, STOP, count=100000)
        except Exception as error:
            raise RuntimeError({"case": case_index, "side": "original", "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC)), "error": str(error)}) from error
        try:
            candidate.cpu.emu_start(candidate.symbols[SYMBOL], STOP, count=100000)
        except Exception as error:
            raise RuntimeError({"case": case_index, "side": "candidate", "pc": hex(candidate.cpu.reg_read(UC_PPC_REG_PC)), "error": str(error)}) from error

        for machine in machines:
            cpu = machine.cpu
            if cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"case": case_index, "error": "prefix did not stop/return"})
            for reg in (UC_PPC_REG_1, UC_PPC_REG_31, UC_PPC_REG_LR,
                        UC_PPC_REG_MSR, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER,
                        UC_PPC_REG_FPSCR):
                if cpu.reg_read(reg) != (original.cpu if machine is candidate else candidate.cpu).reg_read(reg):
                    raise AssertionError({"case": case_index, "register": reg, "original": original.cpu.reg_read(reg),
                                          "candidate": candidate.cpu.reg_read(reg)})
            if bytes(cpu.mem_read(READER, 0x800)) != bytes(initial):
                raise AssertionError("floating-state restore modified the saved context")
            for fpr in range(32):
                if cpu.reg_read(UC_PPC_REG_FPR0 + fpr) != (original.cpu if machine is candidate else candidate.cpu).reg_read(UC_PPC_REG_FPR0 + fpr):
                    raise AssertionError({"case": case_index, "fpr": fpr})
        if reads[original] != reads[candidate]:
            raise AssertionError({"case": case_index, "old_reads": reads[original], "new_reads": reads[candidate]})
        if spr_writes[original] != spr_writes[candidate]:
            raise AssertionError({"case": case_index, "old_spr": spr_writes[original], "new_spr": spr_writes[candidate]})
        expected_gqrs = ([(0x390, 0)] +
                         [(0x390 + i, struct.unpack(">I", initial[0x208 + i * 8:0x20C + i * 8])[0])
                         for i in range(8)]) if hid2 & 0x20000000 else []
        if spr_writes[original] != expected_gqrs:
            raise AssertionError({"case": case_index, "expected_gqr_writes": expected_gqrs,
                                  "actual": spr_writes[original], "hid2_values": [hex(x) for x in hid2_reads[original]]})
        cases.append({"case": case_index, "hid2": hex(hid2), "msr_input": hex(msr_in),
                      "msr_output": hex(original.cpu.reg_read(UC_PPC_REG_MSR)),
                      "memory_reads": len(reads[original]), "gqr_writes": len(spr_writes[original])})

    paths = ["research/audio_stream_helpers_candidates.cpp", "research/audio_copy_adapter_candidates.cpp",
             "research/audio_stream_helpers_candidates.ld", "tools/verify_audio_float_restore_path.py",
             "tools/ppc_harness.py", "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "candidate_symbol": SYMBOL,
              "candidate_address": candidate.symbols[SYMBOL], "original_entry": ENTRY,
              "original_stop_before_global_sync_tail": END, "cases": len(cases),
              "path_only": True, "function_inventory_credit": False, "byte_coverage_credit": 0,
              "scope": "Compares func_8007DF10's MSR/FPSCR setup, optional HID2-selected paired-single load accesses and GQR restoration, and all 32 FPR loads through 0x8007E088. Compares context reads, GQR writes, FPR/FPSCR/MSR/CR/CTR/XER state, stack, r31, LR, and unchanged context. The later global synchronization/callback tail is excluded. Paired-single intermediate register values are not compared because all 32 FPRs are overwritten by the following lfd sequence.",
              "emulator_shims": {"HID2 SPR 0x398": "supplies the saved value at reader+0x390 because Unicorn does not retain this Gekko SPR between instructions",
                                 "Gekko psq_l": "models each W=0 8-byte context read and skips the unsupported opcode; its intermediate FPR values are overwritten by the following 32 lfd instructions"},
              "source_sha256": {p: sha(ROOT / p) for p in paths},
              "elf_path": "build/research/audio_stream_helpers_candidates.elf",
              "elf_sha256": sha(elf), "cases_detail": cases}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    run()
