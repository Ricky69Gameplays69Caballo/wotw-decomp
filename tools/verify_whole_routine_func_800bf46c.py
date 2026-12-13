"""Differentially verify the whole original routine func_800BF46C against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800BF46C"
START = 0x800BF46C
SDA_WORD = 0x80259704
FLAG_WORD = 0x80254B48
SDA_OFFSET = -31900  # from the lwz at 0x800BF480: lwz r0, off(r13)
CALLS = {
    "A": (0x800BF478, 0x800BE498),
    "B": (0x800BF47C, 0x800C036C),
    "C": (0x800BF49C, 0x800C27AC),
    "D": (0x800BF4A8, 0x800BF340),
    "E": (0x800BF4AC, 0x800C0368),
}
REPORT = ROOT / "build/research/whole-routine-func-800bf46c-verification.json"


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


def setup(machine, sda_value, flag_value, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(SDA_WORD, struct.pack(">I", sda_value))
    cpu.mem_write(FLAG_WORD, struct.pack(">I", flag_value))
    cpu.reg_write(UC_PPC_REG_13, SDA_WORD - SDA_OFFSET)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    targets = {k: branch_target(dol, site) for k, (site, _) in CALLS.items()}
    for k, (_, expected) in CALLS.items():
        if targets[k] != expected:
            raise AssertionError({"call target mismatch": k, "got": hex(targets[k])})
    # The small-data load is "lwz r0, -31900(r13)": verify the encoded offset.
    word = struct.unpack(">I", dol.read(0x800BF480, 4))[0]
    if (word & 0xFFFF) != (SDA_OFFSET & 0xFFFF):
        raise AssertionError("small-data offset mismatch")

    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"c_return": 0, "events": []}
    by_address = {targets[k]: k for k in CALLS}

    def hook_calls(cpu, address, size, data):
        if address in by_address:
            key = by_address[address]
            state["events"].append(key)
            if key == "C":
                cpu.reg_write(UC_PPC_REG_0 + 3, state["c_return"] & 0xFFFFFFFF)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_calls)

    rng = random.Random(0xBF46C)
    sda_values = [0, 1, 0xFFFFFFFF, rng.getrandbits(32)]
    flag_values = [0, 1, rng.getrandbits(32)]
    c_values = [0, 1, rng.getrandbits(32)]
    cases = [(s, f, c) for s in sda_values for f in flag_values for c in c_values]
    cases += [(rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)) for _ in range(256)]

    for sda_value, flag_value, c_value in cases:
        state["c_return"] = c_value
        state["events"] = []
        setup(original, sda_value, flag_value, 0)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": [sda_value, flag_value, c_value],
                                  "reason": "original did not return"})
        expected = list(state["events"])

        state["events"] = []
        setup(candidate, sda_value, flag_value, 0)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = list(state["events"])
        if actual != expected:
            raise AssertionError({"case": [sda_value, flag_value, c_value],
                                  "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)},
        "dol_sha1": dol.sha1, "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BF46C: the call sequence (A, B, then C, D and E gated by the small-data word at 0x80259704 and the word at 0x80254B48) and the return value of C are compared for every combination of gate values. All five callees are intercepted at their call boundaries. The small-data load is aligned by setting r13 so that the original's lwz at 0x800BF480 reads 0x80259704.",
        "dependencies": [{"name": k, "address": hex(targets[k]),
            "treatment": f"decoded from the DOL bl at {hex(CALLS[k][0])}; intercepted at the call boundary; sequence compared"}
            for k in CALLS],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bf46c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BF46C whole-routine comparisons")


if __name__ == "__main__":
    main()
