"""Verify cached-sample conversion and event accumulation against the DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_8, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, compile_cpp, load_default_tools

NAME = "FrontendWidgetConvertSamplePairsPath"
START = 0x800CFA00
END = 0x800CFCA0
SELF = 0x81330000
DEST = 0x81331000
OUT = 0x81E11000
REPORT = ROOT / "build/research/frontend-widget-sample-conversion-verification.json"
PAIRS = ((0x3C, 0x3E), (0x40, 0x42), (0x48, 0x4A), (0x4C, 0x4E),
         (0x54, 0x56), (0x58, 0x5A), (0x5C, 0x5E), (0x44, 0x46),
         (0x50, 0x52))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, n, snapshot, event_bits, pairs):
    cpu = machine.cpu
    for reg in range(32):
        cpu.reg_write(UC_PPC_REG_0 + reg, 0)
    rng = random.Random(0xCFCA0 + n)
    record = bytearray(rng.getrandbits(8) for _ in range(0x80))
    for (current_offset, next_offset), (current, next_value) in zip(PAIRS, pairs):
        record[current_offset:current_offset + 2] = struct.pack(">H", current)
        record[next_offset:next_offset + 2] = struct.pack(">H", next_value)
    destination = bytearray(rng.getrandbits(8) for _ in range(0x200))
    cpu.mem_write(SELF, bytes(record))
    cpu.mem_write(DEST, bytes(destination))
    cpu.mem_write(OUT, bytes(4))
    cpu.reg_write(UC_PPC_REG_0, 0x66666667)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_3, 0x10000)
    cpu.reg_write(UC_PPC_REG_4, SELF)
    cpu.reg_write(UC_PPC_REG_5, DEST)
    cpu.reg_write(UC_PPC_REG_6, snapshot)
    cpu.reg_write(UC_PPC_REG_8, event_bits)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "frontend_record_paths")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    capture = {"end": False, "event_bits": None}

    def stop(cpu, address, _size, _user_data):
        if address == END:
            capture["end"] = True
            capture["event_bits"] = cpu.reg_read(UC_PPC_REG_8)
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop, begin=END, end=END)
    edges = [0, 1, 159, 160, 161, 319, 320, 321, 32767, 32768, 65534, 65535]
    cases = []
    for current_index in range(len(edges)):
        for next_index in range(len(edges)):
            pairs = []
            for i in range(9):
                pairs.append((edges[(current_index + i) % len(edges)],
                              edges[(next_index + 2 * i) % len(edges)]))
            cases.append((1, (current_index * 0x111 + next_index * 0x31) & 0xFFFF, pairs))
    rng = random.Random(0xCFA00)
    for _ in range(4096):
        pairs = [(rng.randrange(0x10000), rng.randrange(0x10000)) for _ in PAIRS]
        cases.append((1, rng.getrandbits(32), pairs))
    for _ in range(256):
        pairs = [(rng.randrange(0x10000), rng.randrange(0x10000)) for _ in PAIRS]
        cases.append((0, rng.getrandbits(32), pairs))

    for n, (snapshot, event_bits, pairs) in enumerate(cases):
        setup(original, n, snapshot, event_bits, pairs)
        capture["end"] = False
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=512)
        if not capture["end"]:
            raise AssertionError((n, snapshot, event_bits, "original did not reach join"))
        expected = (bytes(original.cpu.mem_read(SELF, 0x80)),
                    bytes(original.cpu.mem_read(DEST, 0x200)), capture["event_bits"])

        setup(candidate, n, snapshot, event_bits, pairs)
        returned = candidate.call(NAME, SELF, DEST, snapshot, event_bits, OUT)
        actual = (bytes(candidate.cpu.mem_read(SELF, 0x80)),
                  bytes(candidate.cpu.mem_read(DEST, 0x200)),
                  struct.unpack(">I", candidate.cpu.mem_read(OUT, 4))[0])
        if returned != END or actual != expected:
            differences = []
            for area, left, right in (("record", expected[0], actual[0]),
                                      ("destination", expected[1], actual[1])):
                differences.extend((area, i, a, b) for i, (a, b) in enumerate(zip(left, right)) if a != b)
            raise AssertionError((n, snapshot, hex(event_bits), hex(returned),
                                 expected[2], actual[2], differences[:12]))

    source = ROOT / "research/frontend_record_paths.cpp"
    link = ROOT / "research/frontend_record_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "source_sha256": {
            "baserom.dol": sha(ROOT / "baserom.dol"),
            "research/frontend_record_paths.cpp": sha(source),
            "research/frontend_record_paths.ld": sha(link),
            "tools/verify_frontend_widget_sample_conversion.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/frontend_record_paths.elf",
        "elf_sha256": sha(elf), "compile_commands": commands,
        "scope": (f"{len(cases)} pristine-DOL cases from 0x{START:08X} to "
                  f"0x{END:08X}; compares the record, consumer output buffer and "
                  "event accumulator across snapshot and bypass paths."),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
