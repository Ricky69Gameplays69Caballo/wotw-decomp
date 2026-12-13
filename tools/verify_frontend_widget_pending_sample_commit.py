"""Verify common pending-sample commit and delta calculation against the DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, compile_cpp, load_default_tools

NAME = "FrontendWidgetCommitPendingSamplePath"
START = 0x800CF9A4
END = 0x800CFA00
SELF = 0x81330000
DEST = 0x81331000
OUT = 0x81E11000
REPORT = ROOT / "build/research/frontend-widget-pending-sample-commit-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, n, pending, old_value, new_value):
    cpu = machine.cpu
    for reg in range(32):
        cpu.reg_write(UC_PPC_REG_0 + reg, 0)
    rng = random.Random(0xCFA00 + n)
    record = bytearray(rng.getrandbits(8) for _ in range(0x80))
    record[4:8] = struct.pack(">I", rng.getrandbits(32))
    record[0x38:0x3A] = struct.pack(">H", old_value)
    record[0x3A:0x3C] = struct.pack(">H", new_value)
    destination = bytearray(rng.getrandbits(8) for _ in range(0x200))
    cpu.mem_write(SELF, bytes(record))
    cpu.mem_write(DEST, bytes(destination))
    cpu.mem_write(OUT, bytes(8))
    cpu.reg_write(UC_PPC_REG_0, 0x66666667)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_3, 0x10000)
    cpu.reg_write(UC_PPC_REG_4, SELF)
    cpu.reg_write(UC_PPC_REG_5, DEST)
    cpu.reg_write(UC_PPC_REG_6, 0x13579BDF)
    cpu.reg_write(UC_PPC_REG_7, pending)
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
    capture = {"end": False, "locals": None}

    def stop(cpu, address, _size, _user_data):
        if address == END:
            capture["end"] = True
            capture["locals"] = (cpu.reg_read(UC_PPC_REG_6), cpu.reg_read(UC_PPC_REG_7))
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop, begin=END, end=END)
    edge_values = [0, 1, 159, 160, 161, 319, 320, 321,
                   32767, 32768, 65534, 65535]
    cases = [(pending, old, new)
             for pending in (0, 1)
             for old in edge_values
             for new in edge_values]
    rng = random.Random(0xCFA00)
    for _ in range(2048):
        cases.append((rng.randrange(2), rng.randrange(0x10000), rng.randrange(0x10000)))

    for n, (pending, old_value, new_value) in enumerate(cases):
        setup(original, n, pending, old_value, new_value)
        capture["end"] = False
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=96)
        if not capture["end"]:
            raise AssertionError((n, pending, old_value, new_value, "no boundary"))
        expected = (bytes(original.cpu.mem_read(SELF, 0x80)),
                    bytes(original.cpu.mem_read(DEST, 0x200)), capture["locals"])

        setup(candidate, n, pending, old_value, new_value)
        returned = candidate.call(NAME, SELF, DEST, pending, OUT)
        actual = (bytes(candidate.cpu.mem_read(SELF, 0x80)),
                  bytes(candidate.cpu.mem_read(DEST, 0x200)),
                  struct.unpack(">2I", candidate.cpu.mem_read(OUT, 8)))
        if returned != END or actual != expected:
            raise AssertionError((n, pending, old_value, new_value, hex(returned),
                                 expected[2], actual[2]))

    source = ROOT / "research/frontend_record_paths.cpp"
    link = ROOT / "research/frontend_record_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "source_sha256": {
            "baserom.dol": sha(ROOT / "baserom.dol"),
            "research/frontend_record_paths.cpp": sha(source),
            "research/frontend_record_paths.ld": sha(link),
            "tools/verify_frontend_widget_pending_sample_commit.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/frontend_record_paths.elf",
        "elf_sha256": sha(elf), "compile_commands": commands,
        "scope": (f"{len(cases)} pristine-DOL cases from 0x{START:08X} to "
                  f"0x{END:08X}; compares callback flags, destination record, "
                  "local registers, and truncating signed delta across boundaries."),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
