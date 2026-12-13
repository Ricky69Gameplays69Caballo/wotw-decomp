"""Differentially verify the Beach event vtable record-packing helper."""
import hashlib
import itertools
import json
import struct
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, compile_cpp, begin_report, STACK
from unicorn.ppc_const import UC_PPC_REG_1

NAME = "func_800696EC"
ADDR = 0x800696EC
SELF = 0x80140000
RECORDS = 0x80150000
FLAGS = 0x80160000
REPORT = ROOT / "build/research/beach-event-helper-verification.json"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    begin_report(REPORT)
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "beach_event_candidates")
    funcs = {NAME: (ADDR, "gpr")}
    original = PowerPCMachine(dol, funcs)
    candidate = PowerPCMachine(dol, funcs, elf=elf)
    statuses = ((0, 0), (1, 0), (0, 1), (1, 1),
                (2, 3), (3, 2), (0xFF, 1), (1, 0xFF))
    cases = 0
    for state in range(256):
        for pair_index, pair in enumerate(statuses):
            flag_initial = (0, 0x80, 0xFF)[(state + pair_index) % 3]
            obj = bytearray(((i * 37 + state * 11 + pair_index * 19) & 0xFF)
                            for i in range(0x4700))
            obj[0x4668] = state
            obj[0x3280] = pair[0]
            obj[0x3280 + 0xBFC] = pair[1]
            # Raw words include signed zero, infinities, NaNs and ordinary
            # values to verify that the original word-copy path is preserved.
            for player in range(2):
                base = 0x3264 + player * 0xBFC
                words = (0x80000000 | state, 0x7FC00000 | pair_index, 0x3F000000 + player * 0x400000)
                for component, word in enumerate(words):
                    struct.pack_into(">I", obj, base + component * 4, word & 0xFFFFFFFF)
            output = bytes(((i * 23 + state + pair_index) & 0xFF) for i in range(0x40))
            for machine in (original, candidate):
                machine.cpu.mem_write(SELF, bytes(obj))
                machine.cpu.mem_write(RECORDS, output)
                machine.cpu.mem_write(FLAGS, bytes([flag_initial]) + bytes(15))
            original_result = original.call(NAME, SELF, RECORDS, FLAGS)
            candidate_result = candidate.call(NAME, SELF, RECORDS, FLAGS)
            if original_result != candidate_result:
                raise AssertionError((state, pair, "return", original_result, candidate_result))
            if original.cpu.reg_read(UC_PPC_REG_1) != STACK or candidate.cpu.reg_read(UC_PPC_REG_1) != STACK:
                raise AssertionError((state, pair, "stack not restored"))
            for address, size, label in ((SELF, 0x4700, "object"),
                                         (RECORDS, 0x40, "record buffer"),
                                         (FLAGS, 16, "flags")):
                old = bytes(original.cpu.mem_read(address, size))
                new = bytes(candidate.cpu.mem_read(address, size))
                if old != new:
                    offset = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
                    raise AssertionError((state, pair, label, hex(address + offset), old[offset], new[offset]))
            cases += 1
    report = {
        "status": "passed", "address": ADDR, "dol_sha1": dol.sha1,
        "scope": "2,048 pristine-DOL comparisons across all 256 state-byte values, eight two-player status combinations and rotating initial flag bytes. Compares return value, full 0x4700-byte event object, 0x40-byte output buffer, flag storage and restored stack. Position components exercise raw IEEE-754 bit patterns, including signed zero and NaNs.",
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/beach_event_candidates.cpp": sha(ROOT / "research/beach_event_candidates.cpp"),
                          "asm/SpecialEvents/SE_Beach.s": sha(ROOT / "asm/SpecialEvents/SE_Beach.s"),
                          "tools/verify_beach_event_helper.py": sha(Path(__file__)),
                          "research/beach_event_candidates.ld": sha(ROOT / "research/beach_event_candidates.ld")},
        "elf_path": "build/research/beach_event_candidates.elf", "elf_sha256": sha(elf),
        "per_function": {NAME: cases}, "per_function_addresses": {NAME: ADDR}
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": cases, "report": str(REPORT)}, indent=2))

if __name__ == "__main__":
    main()
