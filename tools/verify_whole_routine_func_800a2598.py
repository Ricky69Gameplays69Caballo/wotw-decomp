"""Differentially verify the whole original routine func_800A2598 (CARD control block checksum) against the pristine DOL.

__CARDGetControlBlock (0x8009E3AC, decoded from the bl at 0x800A25C8) and __CARDPutControlBlock (0x8009E464, decoded from the bl at
0x800A2644) are intercepted. The getter writes a control block address through the pointer it receives and returns a scripted
status; the put returns a scripted value. The control block's +0x80 pointer names a 0x20-byte data block with random words. Channels
are -1, 0, 1, 2 and random values; channels outside 0 and 1 return -128 without calling the getter. The output words, the data block,
the return value and the recorded calls are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800A2598"
START = 0x800A2598
GET, PUT = 0x8009E3AC, 0x8009E464
CALLS = {0x800A25C8: GET, 0x800A2644: PUT}
BLOCK, DATA, OUTPUT = 0x81130100, 0x81130200, 0x81130300
REPORT = ROOT / "build/research/whole-routine-func-800a2598-verification.json"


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
    state = {"events": [], "status": 0, "put": 0}

    def hook(cpu, address, size, data):
        if address == GET:
            channel = cpu.reg_read(UC_PPC_REG_3)
            out = cpu.reg_read(UC_PPC_REG_4)
            state["events"].append(("get", channel))
            if state["status"] >= 0:
                cpu.mem_write(out, BLOCK.to_bytes(4, "big"))
            cpu.reg_write(UC_PPC_REG_3, state["status"] & 0xFFFFFFFF)
        elif address == PUT:
            state["events"].append(("put", cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_3, state["put"] & 0xFFFFFFFF)
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xA2598)
    cases = []
    for _ in range(96):
        channel = rng.choice([0, 1, 0, 1, -1, 2, rng.getrandbits(32)])
        status = rng.choice([0, 0, 1, -1, -3]) if channel in (0, 1) else 0
        put = rng.getrandbits(32)
        cases.append((channel, status, put, rng.getrandbits(32)))

    def run(machine, start, channel, status, put, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["status"] = status
        state["put"] = put
        cpu.mem_write(BLOCK + 0x80, DATA.to_bytes(4, "big"))
        cpu.mem_write(DATA, bytes(local.getrandbits(8) for _ in range(0x20)))
        cpu.mem_write(OUTPUT, bytes(8))
        cpu.reg_write(UC_PPC_REG_3, channel & 0xFFFFFFFF)
        cpu.reg_write(UC_PPC_REG_4, OUTPUT)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3) & 0xFFFFFFFF, list(state["events"]),
            bytes(cpu.mem_read(OUTPUT, 8)), bytes(cpu.mem_read(DATA, 0x20)))

    branches = {"out_of_range": 0, "status_error": 0, "checksum": 0}
    for index_case, (channel, status, put, seed) in enumerate(cases):
        expected = run(original, START, channel, status, put, seed)
        actual = run(candidate, candidate.symbols[NAME], channel, status, put, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "channel": channel, "expected": expected[0], "actual": actual[0]})
        if channel not in (0, 1):
            branches["out_of_range"] += 1
        elif status < 0:
            branches["status_error"] += 1
        else:
            branches["checksum"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800A2598: 96 cases with channels -1, 0, 1, 2 and random values, getter statuses zero, one or negative, and random data words. __CARDGetControlBlock and __CARDPutControlBlock are intercepted with the getter writing the block address through its pointer; the decoded bl sites are asserted. The output words, the 0x20-byte data block, the return value and the recorded calls are compared in full. Branch counts: " + json.dumps(branches) + ".",
        "dependencies": [
            {"name": "__CARDGetControlBlock", "address": hex(GET), "treatment": "decoded from DOL bl at 0x800A25C8; intercepted; writes block address; scripted status"},
            {"name": "__CARDPutControlBlock", "address": hex(PUT), "treatment": "decoded from DOL bl at 0x800A2644; intercepted; scripted return"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800a2598.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800A2598 whole-routine comparisons; branches {branches}")


if __name__ == "__main__":
    main()
