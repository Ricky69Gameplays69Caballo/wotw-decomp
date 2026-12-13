"""Differentially verify the whole original routine func_80091C70 (SI channel status) against the pristine DOL.

OSDisableInterrupts (0x8008B060) and OSRestoreInterrupts (0x8008B088) are intercepted; the restore records its argument and the disable
returns a scripted interrupt state. Both bl sites are decoded from the DOL and asserted (0x80091C94 and 0x80091CD8). The 0xCC000000 page is
mapped as plain memory so the SI status word at 0xCC006438 and the channel block at 0xCC006400 are observed. Channels are 0 to 3; the
status word is random so bits 0x8 and 0x20 both occur. The state at 0x801EE1E0, the table at 0x80185D40, the MMIO page words, the return
value and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_80091C70"
START = 0x80091C70
DISABLE, RESTORE = 0x8008B060, 0x8008B088
CALLS = {0x80091C94: DISABLE, 0x80091CD8: RESTORE}
MMIO_PAGE, MMIO_SIZE = 0xCC000000, 0x10000
MMIO_STATUS, MMIO_CHANNEL = 0xCC006438, 0xCC006400
TABLE, TABLE_SIZE = 0x80185D40, 0x10
STATE, STATE_SIZE = 0x801EE1E0, 0x200
REPORT = ROOT / "build/research/whole-routine-func-80091c70-verification.json"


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
    for site, target in CALLS.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    for machine in (original, candidate):
        machine.cpu.mem_map(MMIO_PAGE, MMIO_SIZE)
    state = {"events": [], "interrupts": 0}

    def hook(cpu, address, size, data):
        if address == DISABLE:
            state["events"].append(("disable",))
            cpu.reg_write(UC_PPC_REG_3, state["interrupts"])
        elif address == RESTORE:
            state["events"].append(("restore", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x80091C70)
    cases = []
    for _ in range(96):
        channel = rng.randrange(0, 4)
        status = rng.getrandbits(32)
        if rng.random() < 0.6:
            status |= rng.choice([0x8, 0x20, 0x28]) << ((3 - channel) * 8)
        table_word = rng.choice([0, 0x80, 0x7F, rng.getrandbits(32)])
        cases.append((channel, status, table_word, rng.getrandbits(32), rng.getrandbits(32)))

    def run(machine, start, channel, status, table_word, interrupts, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["interrupts"] = interrupts
        cpu.mem_write(STATE, bytes(local.getrandbits(8) for _ in range(STATE_SIZE)))
        cpu.mem_write(TABLE, table_word.to_bytes(4, "big") + bytes(local.getrandbits(8) for _ in range(12)))
        cpu.mem_write(MMIO_STATUS, status.to_bytes(4, "big"))
        cpu.mem_write(MMIO_CHANNEL + channel * 12 + 4, local.getrandbits(32).to_bytes(4, "big"))
        cpu.mem_write(MMIO_CHANNEL + channel * 12 + 8, local.getrandbits(32).to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_3, channel)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]),
            bytes(cpu.mem_read(STATE, STATE_SIZE)), bytes(cpu.mem_read(TABLE, TABLE_SIZE)),
            bytes(cpu.mem_read(MMIO_CHANNEL, 0x40)), bytes(cpu.mem_read(MMIO_STATUS, 4)))

    results = {0: 0, 1: 0}
    for index_case, (channel, status, table_word, interrupts, seed) in enumerate(cases):
        expected = run(original, START, channel, status, table_word, interrupts, seed)
        actual = run(candidate, candidate.symbols[NAME], channel, status, table_word, interrupts, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "channel": channel, "status": hex(status),
                "expected": expected[0], "actual": actual[0]})
        results[expected[0]] = results.get(expected[0], 0) + 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_80091C70: 96 cases over channels 0 to 3, random SI status words with bits 0x8 and 0x20 set in about 60% of cases, random table words, and random channel and state contents. OSDisableInterrupts and OSRestoreInterrupts are intercepted (restore argument recorded). Both bl sites are decoded and asserted. The state block, the table, the MMIO channel and status words and the recorded calls are compared in full. Return counts: " + json.dumps({str(k): v for k, v in sorted(results.items())}) + ".",
        "dependencies": [
            {"name": "OSDisableInterrupts", "address": hex(DISABLE), "treatment": "decoded from DOL bl at 0x80091C94; intercepted; scripted state"},
            {"name": "OSRestoreInterrupts", "address": hex(RESTORE), "treatment": "decoded from DOL bl at 0x80091CD8; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_80091c70.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_80091C70 whole-routine comparisons; returns {dict(sorted(results.items()))}")


if __name__ == "__main__":
    main()
