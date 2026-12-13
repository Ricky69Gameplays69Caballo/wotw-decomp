"""Differentially verify the whole original routine func_800AE944 (slot reset walker) against the pristine DOL.

The routine reads a key halfword from the object in r3 and a state pointer from *r4. It finds the first table slot at or after 2
whose word is 0xFF, walks that slot's row array and its two halfword-triple arrays, and returns the reset count. The cache helper
func_80089D50 (0x80089D50) is called twice, at the decoded bl sites 0x800AEA38 and 0x800AEA44. It is intercepted in both machines:
the arguments are recorded and the call returns through LR without running (it only issues data-cache block stores, which have no
emulated memory effect). The fixture places the 0xFF slot at a random index in 2..255 and fills the rows with random bytes. The
object, state, table, descriptor, rows and the two arrays are compared in full, together with the intercepted calls and r3.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800AE944"
START = 0x800AE944
HELPER = 0x80089D50
CALL_SITES = (0x800AEA38, 0x800AEA44)
R13 = 0x802613A0
OBJECT, POINTER, STATE, TABLE, DESCRIPTOR, ROWS, FIRST, SECOND = (0x81260000, 0x81270000, 0x81200000, 0x81210000,
    0x81220000, 0x81230000, 0x81240000, 0x81250000)
REGIONS = [(OBJECT, 0x40), (STATE, 0x40), (TABLE, 0x800), (DESCRIPTOR, 0x1000), (ROWS, 0x1000), (FIRST, 0x1000),
    (SECOND, 0x1000), (POINTER, 4)]
REPORT = ROOT / "build/research/whole-routine-func-800ae944-verification.json"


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
    for site in CALL_SITES:
        if branch_target(dol, site) != HELPER:
            raise AssertionError({"call site": hex(site), "target": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"calls": []}

    def hook(cpu, address, size, data):
        if address != HELPER:
            return
        state["calls"].append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x800AE944)

    def fixture(local):
        """Build one random fixture as a list of (address, bytes) writes."""
        writes = []
        for address, length in REGIONS:
            if address == POINTER:
                continue
            writes.append((address, bytes(local.getrandbits(8) for _ in range(length))))
        table = bytearray(local.getrandbits(8) for _ in range(0x800))
        slot_target = local.randrange(2, 256)
        for slot in range(2, 256):
            word = table[slot * 8:slot * 8 + 4]
            if slot == slot_target:
                table[slot * 8:slot * 8 + 4] = b"\x00\x00\x00\xff"
            elif word == b"\x00\x00\x00\xff":
                table[slot * 8:slot * 8 + 4] = b"\x00\x00\x00\xfe"
        writes = [w for w in writes if w[0] != TABLE]
        writes.append((TABLE, bytes(table)))
        writes = [w for w in writes if w[0] != STATE]
        state_bytes = bytearray(local.getrandbits(8) for _ in range(0x40))
        state_bytes[0x0C:0x10] = TABLE.to_bytes(4, "big")
        state_bytes[0x08:0x0C] = DESCRIPTOR.to_bytes(4, "big")
        writes.append((STATE, bytes(state_bytes)))
        row_count = local.randrange(0, 60)
        descriptor = bytearray(local.getrandbits(8) for _ in range(0x1000))
        descriptor[0x02:0x04] = row_count.to_bytes(2, "big")
        descriptor[0x04:0x08] = SECOND.to_bytes(4, "big")
        entry = slot_target * 8
        descriptor[entry + 0x04:entry + 0x08] = ROWS.to_bytes(4, "big")
        descriptor[entry + 0x14:entry + 0x18] = FIRST.to_bytes(4, "big")
        writes = [w for w in writes if w[0] != DESCRIPTOR]
        writes.append((DESCRIPTOR, bytes(descriptor)))
        obj = bytearray(local.getrandbits(8) for _ in range(0x40))
        key = local.choice([local.randrange(0, 256), local.randrange(0, 0x200), 0, 0xFF])
        obj[0x30:0x32] = key.to_bytes(2, "big")
        writes = [w for w in writes if w[0] != OBJECT]
        writes.append((OBJECT, bytes(obj)))
        writes.append((POINTER, STATE.to_bytes(4, "big")))
        return writes

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        for address, data in fixture(local):
            cpu.mem_write(address, data)
        state["calls"] = []
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_4, POINTER)
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=200000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return", "pc": hex(cpu.reg_read(UC_PPC_REG_PC)),
                "r3": hex(cpu.reg_read(UC_PPC_REG_3)), "r4": hex(cpu.reg_read(UC_PPC_REG_4))})
        memory = [bytes(cpu.mem_read(address, length)) for address, length in REGIONS]
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["calls"]), memory)

    results = {}
    seeds = [rng.getrandbits(32) for _ in range(96)]
    for index_case, seed in enumerate(seeds):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed, "expected_count": expected[0],
                "actual_count": actual[0]})
        results[str(expected[0])] = results.get(str(expected[0]), 0) + 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(seeds)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800AE944: 96 fixtures with a random key, a random 0xFF slot in 2..255, random row bytes and up to 59 rows. The cache helper func_80089D50 is called twice at 0x800AEA38 and 0x800AEA44 (decoded and asserted); it is intercepted in both machines and its arguments are compared. The object, state, table, descriptor, row, and two halfword arrays are compared in full, with r3 as the return value. Return values: " + json.dumps(results) + ".",
        "dependencies": [
            {"name": "func_80089D50", "address": hex(HELPER), "treatment": "decoded from DOL bl at 0x800AEA38 and 0x800AEA44; intercepted; arguments recorded; returns through LR (data cache block helper, no emulated memory effect)"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800ae944.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(seeds)} pristine-DOL func_800AE944 whole-routine comparisons; counts {results}")


if __name__ == "__main__":
    main()
