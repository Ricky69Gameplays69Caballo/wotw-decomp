"""Differentially verify the whole original routines func_800C95CC and func_800C9624 against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

ROUTINES = {
    # name: (entry, callee call site, callee target, store site that addresses the SDA word)
    "func_800C95CC": (0x800C95CC, 0x800C95F4, 0x800C78D8, 0x800C95E8),
    "func_800C9624": (0x800C9624, 0x800C964C, 0x800C7868, 0x800C9640),
}
SDA_WORD = 0x80259F48
OUT = 0x81350000
REPORT = ROOT / "build/research/whole-routine-func-800c95-verification.json"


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


def sda_offset(dol, address):
    word = struct.unpack(">I", dol.read(address, 4))[0]
    if ((word >> 16) & 31) != 13:
        raise AssertionError(f"not an r13-relative access at {address:#x}")
    value = word & 0xFFFF
    return value - 0x10000 if value & 0x8000 else value


def setup(machine, r13_value, out_value, a, b, c, word_before, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(SDA_WORD, struct.pack(">I", word_before))
    cpu.mem_write(OUT, struct.pack(">I", out_value))
    cpu.reg_write(UC_PPC_REG_13, r13_value)
    cpu.reg_write(UC_PPC_REG_3, OUT)
    cpu.reg_write(UC_PPC_REG_4, a)
    cpu.reg_write(UC_PPC_REG_5, b)
    cpu.reg_write(UC_PPC_REG_6, c)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    _ = rng


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    originals = {}
    r13_values = {}
    for name, (entry, call_site, target, sda_site) in ROUTINES.items():
        if branch_target(dol, call_site) != target:
            raise AssertionError(f"{name}: callee target mismatch")
        r13_values[name] = SDA_WORD - sda_offset(dol, sda_site)
        originals[name] = PowerPCMachine(dol, {f"original_{name}": (entry, "gpr")})
    candidates = PowerPCMachine(dol, {n: (0, None) for n in ROUTINES}, elf=elf)

    state = {"status": 0, "word_after": 0, "events": []}
    target_names = {ROUTINES[n][2]: n for n in ROUTINES}

    def hook_callee(cpu, address, size, data):
        if address in target_names:
            state["events"].append((target_names[address],
                                    cpu.reg_read(UC_PPC_REG_0 + 3), cpu.reg_read(UC_PPC_REG_0 + 4),
                                    cpu.reg_read(UC_PPC_REG_0 + 5)))
            # The callee may write the SDA word; that write is what the caller then observes.
            cpu.mem_write(SDA_WORD, struct.pack(">I", state["word_after"]))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["status"] & 0xFFFFFFFF)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in list(originals.values()) + [candidates]:
        m.cpu.hook_add(UC_HOOK_CODE, hook_callee)

    rng = random.Random(0x95CC)
    statuses = [0, 1, 0xFFFFFFFF, rng.getrandbits(32)]
    words = [0, 1, 0x12345678, rng.getrandbits(32)]
    outs = [0, 0x55AA55AA]
    cases = []
    for name in ROUTINES:
        for status in statuses:
            for word_after in words:
                for out_value in outs:
                    cases.append((name, status, word_after, out_value, rng.getrandbits(32),
                                  rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))
        for _ in range(128):
            cases.append((name, rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32),
                          rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    counts = {n: 0 for n in ROUTINES}
    for name, status, word_after, out_value, a, b, c, word_before in cases:
        state["status"] = status
        state["word_after"] = word_after
        r13_value = r13_values[name]
        entry = ROUTINES[name][0]

        state["events"] = []
        original = originals[name]
        setup(original, r13_value, out_value, a, b, c, word_before, 0)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(entry, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"routine": name, "reason": "original did not return"})
        expected = (bytes(original.cpu.mem_read(OUT, 4)), bytes(original.cpu.mem_read(SDA_WORD, 4)),
                    list(state["events"]))

        state["events"] = []
        setup(candidates, r13_value, out_value, a, b, c, word_before, 0)
        candidates.cpu.emu_start(candidates.symbols[name], STOP, count=100000)
        actual = (bytes(candidates.cpu.mem_read(OUT, 4)), bytes(candidates.cpu.mem_read(SDA_WORD, 4)),
                  list(state["events"]))
        if actual != expected:
            raise AssertionError({"routine": name, "expected": [expected[0].hex(), expected[1].hex(), expected[2]],
                                  "actual": [actual[0].hex(), actual[1].hex(), actual[2]]})
        counts[name] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {n: counts[n] for n in ROUTINES},
        "dol_sha1": dol.sha1,
        "address": {n: hex(ROUTINES[n][0]) for n in ROUTINES},
        "routes": ["return via LR"],
        "scope": "Whole-routine differential checks of func_800C95CC and func_800C9624: the small-data word at 0x80259F48 is cleared, the three-argument callee (func_800C78D8 and func_800C7868, intercepted at their call boundaries with the arguments recorded and compared) returns a controlled status, and the word and output pointer are then compared. The callee may update the word, and the caller's observed value is compared in both executions. The SDA word is aligned with r13 by the verifier.",
        "dependencies": [
            {"name": "func_800C78D8", "address": "0x800C78D8",
             "treatment": "decoded from the DOL bl at 0x800C95F4; intercepted at the call boundary; arguments compared; controlled return value and SDA word update"},
            {"name": "func_800C7868", "address": "0x800C7868",
             "treatment": "decoded from the DOL bl at 0x800C964C; intercepted at the call boundary; arguments compared; controlled return value and SDA word update"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c95.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {sum(counts.values())} pristine-DOL func_800C95CC/func_800C9624 whole-routine comparisons")


if __name__ == "__main__":
    main()
