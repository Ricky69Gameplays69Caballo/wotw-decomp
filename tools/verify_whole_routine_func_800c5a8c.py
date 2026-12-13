"""Differentially verify the whole original routine func_800C5A8C against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C5A8C"
START = 0x800C5A8C
SCALE_ADDR = 0x800F9A40
OBJECT = 0x81350000
REPORT = ROOT / "build/research/whole-routine-func-800c5a8c-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, object_value, value, object_bytes):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(OBJECT, object_bytes)
    cpu.reg_write(UC_PPC_REG_3, object_value)
    cpu.reg_write(UC_PPC_REG_4, value)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    scale = struct.unpack(">f", dol.read(SCALE_ADDR, 4))[0]
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    rng = random.Random(0x5A8C)
    values = [0, 1, 0xFFFFFFFF, 0x7FFFFFFF, 0x80000000, 0x00010000, 0xFFFF0000, 12345,
              0xFFFFF000, 0x00001234, rng.getrandbits(32)]
    cases = []
    for value in values:
        cases.append((0, value, b"\x00" * 0x20))
        cases.append((OBJECT, value, bytes(rng.getrandbits(8) for _ in range(0x20))))
    for _ in range(512):
        cases.append((OBJECT, rng.getrandbits(32), bytes(rng.getrandbits(8) for _ in range(0x20))))

    for object_value, value, object_bytes in cases:
        setup(original, object_value, value, object_bytes)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "original did not return", "value": hex(value)})
        expected = bytes(original.cpu.mem_read(OBJECT, 0x20))

        setup(candidate, object_value, value, object_bytes)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = bytes(candidate.cpu.mem_read(OBJECT, 0x20))
        if actual != expected:
            raise AssertionError({"object": hex(object_value), "value": hex(value),
                                  "expected": expected.hex(), "actual": actual.hex()})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C5A8C: a null object skips the store; otherwise the signed argument is converted to float, multiplied by the DOL constant at 0x800F9A40, truncated with fctiwz semantics (out-of-range and NaN give 0x80000000), shifted left 16, and stored to object+0x5C. The object block (32 bytes) is compared for null and non-null objects and for edge values of the argument.",
        "dependencies": [{"name": "scale constant", "address": hex(SCALE_ADDR),
            "treatment": "read from the pristine DOL data; value " + repr(scale)}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c5a8c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C5A8C whole-routine comparisons")


if __name__ == "__main__":
    main()
