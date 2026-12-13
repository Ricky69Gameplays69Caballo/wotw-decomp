"""Differentially verify the whole original routine func_800A3AD8 (card block setup) against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800A3AD8"
START = 0x800A3AD8
LIS_SITE, ADDI_SITE = 0x800A3AE4, 0x800A3AEC  # lis r8,__CARDBlock@ha ; addi r0,r8,__CARDBLOCK@l
CALLBACK_ADDI_SITE = 0x800A3B18               # addi r0,r5,lbl_800A39FC@l
CALLEE_CALL, CALLEE = 0x800A3B28, 0x8009E0C4
CALLBACK = 0x800A39FC
STRIDE = 0x110
REPORT = ROOT / "build/research/whole-routine-func-800a3ad8-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def branch_target(dol, address):
    word = struct.unpack(">I", dol.read(address, 4))[0]
    if (word >> 26) != 18 or (word & 3) != 1:
        raise AssertionError(f"not a bl at {address:#x}")
    offset = word & 0x03FFFFFC
    if offset & 0x02000000:
        offset -= 0x04000000
    return (address + offset) & 0xFFFFFFFF


def setup(machine, index, a4, a5, a6, a7, table_bytes):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(TABLE + index * STRIDE, table_bytes)
    cpu.reg_write(UC_PPC_REG_3, index & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_4, a4)
    cpu.reg_write(UC_PPC_REG_5, a5)
    cpu.reg_write(UC_PPC_REG_6, a6)
    cpu.reg_write(UC_PPC_REG_7, a7)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


TABLE = 0


def main():
    global TABLE
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")

    # Decode the table base from the lis/addi pair: lis r8, hi ; addi r0, r8, lo.
    lis = struct.unpack(">I", dol.read(LIS_SITE, 4))[0]
    addi = struct.unpack(">I", dol.read(ADDI_SITE, 4))[0]
    hi = lis & 0xFFFF
    lo = addi & 0xFFFF
    lo = lo - 0x10000 if lo & 0x8000 else lo
    TABLE = ((hi << 16) + lo) & 0xFFFFFFFF
    if TABLE != 0x801EF950:
        raise AssertionError({"card block table": hex(TABLE)})

    callback_lo = struct.unpack(">I", dol.read(CALLBACK_ADDI_SITE, 4))[0] & 0xFFFF
    if (0x800A0000 + callback_lo) != CALLBACK:
        raise AssertionError({"callback address": hex(0x800A0000 + callback_lo)})
    if branch_target(dol, CALLEE_CALL) != CALLEE:
        raise AssertionError("callee target mismatch")

    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "return": 0}

    def hook(cpu, address, size, data):
        if address == CALLEE:
            state["events"].append((cpu.reg_read(UC_PPC_REG_0 + 3), cpu.reg_read(UC_PPC_REG_0 + 4)))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["return"] & 0xFFFFFFFF)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x3AD8)
    cases = []
    for index in (0, 1, 2, 3):
        for flag in (0, 1, rng.getrandbits(32)):
            for ret in (0, 1, 0xFFFFFFFD, rng.getrandbits(32)):
                for _ in range(2):
                    a4, a5, a6, a7 = (rng.getrandbits(32) for _ in range(4))
                    table = struct.pack(">I", flag) + bytes(rng.getrandbits(8) for _ in range(STRIDE - 4))
                    cases.append((index, a4, a5, a6, a7, table, ret))

    for index, a4, a5, a6, a7, table, ret in cases:
        state["return"] = ret
        state["events"] = []
        setup(original, index, a4, a5, a6, a7, table)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "original did not return"})
        expected = (original.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                    bytes(original.cpu.mem_read(TABLE + index * STRIDE, STRIDE)))

        state["events"] = []
        setup(candidate, index, a4, a5, a6, a7, table)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = (candidate.cpu.reg_read(UC_PPC_REG_0 + 3), list(state["events"]),
                  bytes(candidate.cpu.mem_read(TABLE + index * STRIDE, STRIDE)))
        if actual != expected:
            raise AssertionError({"case": index, "expected": [expected[0], expected[1]],
                                  "actual": [actual[0], actual[1]], "block_equal": actual[2] == expected[2]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800A3AD8: the card-block table base (0x801EF950, decoded from lis/addi) with block = base + index*0x110; a zero flag returns -3; otherwise the four fields are stored and func_8009E0C4 is called with (index, 0x800A39FC), intercepted with its arguments compared and a controlled return value. The full 0x110-byte block is compared.",
        "dependencies": [{"name": "func_8009E0C4", "address": hex(CALLEE),
            "treatment": "decoded from the DOL bl at 0x800A3B28; intercepted; arguments (index, callback) compared; controlled return value"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800a3ad8.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800A3AD8 whole-routine comparisons")


if __name__ == "__main__":
    main()
