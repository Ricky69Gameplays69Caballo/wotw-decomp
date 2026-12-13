"""Differentially verify the whole original routine CHR_ReturnFrameConstructor (0x800B0914) against the pristine DOL.

CHRI_InitCharacterFrame (0x800AF1AC, decoded from the bl at 0x800B096C) is intercepted. It is given the stack frame pointer and the character, and the
interception writes the fixture's first index (halfword at frame+4), second index (halfword at frame+6) and float (word at frame+8) into that frame
before returning. The float is chosen to cover below, equal to, above and NaN relative to the 0.01f constant at 0x800F79C4. The character record
at 0x81120000 holds a table pointer at +0x38 (zero in about a tenth of cases) and a halfword at +0x30; the table at 0x81160000 has 16-byte entries
whose +8 word is a base pointer to a 32-byte-entry array at 0x81170000. The source triple is at 0x81130000. The output at 0x81110000, the character,
the table, the base array and the recorded call are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_13)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "CHR_ReturnFrameConstructor"
START = 0x800B0914
INIT = 0x800AF1AC
CALL_SITE = 0x800B096C
CHARACTER, OUTPUT, SOURCE, TABLE, BASES = 0x81120000, 0x81110000, 0x81130000, 0x81160000, 0x81170000
REPORT = ROOT / "build/research/whole-routine-chr-returnframe-verification.json"
FLOAT_BITS = [0x00000000, 0x3C23D70A, 0x3C23D709, 0x3F800000, 0xBF800000, 0x7FC00000, 0x3C000000, 0x41200000]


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


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, CALL_SITE) != INIT:
        raise AssertionError({"call target": hex(branch_target(dol, CALL_SITE))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "first": 0, "second": 0, "float_bits": 0}

    def hook(cpu, address, size, data):
        if address == INIT:
            frame = cpu.reg_read(UC_PPC_REG_3)
            character = cpu.reg_read(UC_PPC_REG_4)
            state["events"].append(("init", character))
            cpu.mem_write(frame + 4, (state["first"] & 0xFFFF).to_bytes(2, "big"))
            cpu.mem_write(frame + 6, (state["second"] & 0xFFFF).to_bytes(2, "big"))
            cpu.mem_write(frame + 8, state["float_bits"].to_bytes(4, "big"))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xC0B0914)
    cases = []
    for _ in range(96):
        table_present = rng.random() < 0.9
        first = rng.randrange(0, 4)
        second = rng.randrange(0, 4)
        float_bits = rng.choice(FLOAT_BITS + [rng.getrandbits(32)])
        index = rng.randrange(0, 4)
        cases.append((table_present, first, second, float_bits, index, rng.getrandbits(32)))

    def run(machine, start, table_present, first, second, float_bits, index, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["first"] = first
        state["second"] = second
        state["float_bits"] = float_bits
        cpu.mem_write(SOURCE, bytes(local.getrandbits(8) for _ in range(12)))
        cpu.mem_write(OUTPUT, bytes(local.getrandbits(8) for _ in range(0x40)))
        character = bytearray(local.getrandbits(8) for _ in range(0x40))
        character[0x38:0x3C] = (TABLE if table_present else 0).to_bytes(4, "big")
        character[0x30:0x32] = local.getrandbits(16).to_bytes(2, "big")
        cpu.mem_write(CHARACTER, bytes(character))
        cpu.mem_write(TABLE, bytes(local.getrandbits(8) for _ in range(0x40)))
        for k in range(4):
            cpu.mem_write(TABLE + 16 * k + 8, BASES.to_bytes(4, "big"))
        cpu.mem_write(BASES, bytes(local.getrandbits(8) for _ in range(0x100)))
        cpu.reg_write(UC_PPC_REG_3, OUTPUT)
        cpu.reg_write(UC_PPC_REG_4, CHARACTER)
        cpu.reg_write(UC_PPC_REG_5, index)
        cpu.reg_write(UC_PPC_REG_6, SOURCE)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]), bytes(cpu.mem_read(OUTPUT, 0x40)),
            bytes(cpu.mem_read(CHARACTER, 0x40)), bytes(cpu.mem_read(TABLE, 0x40)), bytes(cpu.mem_read(BASES, 0x100)))

    results = {}
    for index_case, (table_present, first, second, float_bits, index, seed) in enumerate(cases):
        args = (table_present, first, second, float_bits, index, seed)
        expected = run(original, START, *args)
        actual = run(candidate, candidate.symbols[NAME], *args)
        if actual != expected:
            raise AssertionError({"case": index_case, "expected": expected[0], "actual": actual[0]})
        results[str(expected[0])] = results.get(str(expected[0]), 0) + 1

    source_file = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of CHR_ReturnFrameConstructor: 96 cases with a table pointer present in about nine tenths, indices 0 to 3, and floats covering below, equal to, above and NaN relative to 0.01f. CHRI_InitCharacterFrame (0x800AF1AC, decoded from the bl at 0x800B096C) is intercepted; it writes the fixture's frame fields. The output, the character, the table, the base array and the recorded call are compared in full. Return values: " + json.dumps(results) + ".",
        "dependencies": [
            {"name": "CHRI_InitCharacterFrame", "address": hex(INIT), "treatment": "decoded from DOL bl at 0x800B096C; intercepted; writes the frame's indices and float from the fixture; character argument recorded"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source_file),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_chr_returnframe.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL CHR_ReturnFrameConstructor whole-routine comparisons; returns {results}")


if __name__ == "__main__":
    main()
