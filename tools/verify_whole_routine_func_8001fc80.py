"""Differentially verify the whole original routine func_8001FC80 (four-entry dispatch to func_80010700) against the pristine DOL.

func_80010700 is intercepted at its call boundary, recording its three arguments in order. Its two bl sites (0x8001FD24 for modes 0 to 2
and 0x8001FD44 for mode 3) are decoded from the DOL and asserted. The object block at 0x81130100 (0x3600 bytes, covering the mode bytes)
is random with each mode byte drawn from -3 to 5 (so other modes occur), and the owner block at 0x81140000 holds a random word at +0x518.
The global at 0x801A5B44 names the owner. The recorded calls and the object block are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8001FC80"
START = 0x8001FC80
CALLEE = 0x80010700
CALL_SITES = [0x8001FD24, 0x8001FD44]
OBJECT, OBJECT_SIZE = 0x81130100, 0x3600
OWNER, OWNER_SIZE = 0x81140000, 0x600
OWNER_GLOBAL = 0x801A5B44
REPORT = ROOT / "build/research/whole-routine-func-8001fc80-verification.json"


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
        if branch_target(dol, site) != CALLEE:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == CALLEE:
            state["events"].append(("call", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                cpu.reg_read(UC_PPC_REG_5)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8001FC80)
    cases = []
    for _ in range(96):
        modes = [rng.randrange(-3, 6) & 0xFF for _ in range(4)]
        owner_word = rng.getrandbits(32)
        cases.append((modes, owner_word, rng.getrandbits(32)))

    def run(machine, start, modes, owner_word, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        block = bytearray(local.getrandbits(8) for _ in range(OBJECT_SIZE))
        for index, mode in enumerate(modes):
            block[0x3398 + 0x90 * index] = mode
        cpu.mem_write(OBJECT, bytes(block))
        cpu.mem_write(OWNER_GLOBAL, OWNER.to_bytes(4, "big"))
        owner = bytearray(local.getrandbits(8) for _ in range(OWNER_SIZE))
        owner[0x518:0x51C] = owner_word.to_bytes(4, "big")
        cpu.mem_write(OWNER, bytes(owner))
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)))

    branches = {"calls": 0, "no_calls": 0}
    for index_case, (modes, owner_word, seed) in enumerate(cases):
        expected = run(original, START, modes, owner_word, seed)
        actual = run(candidate, candidate.symbols[NAME], modes, owner_word, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "modes": modes, "expected": expected[0], "actual": actual[0]})
        branches["calls" if expected[0] else "no_calls"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8001FC80: 96 cases with four mode bytes from -3 to 5 (modes other than 0 to 3 make no call), and a random owner word at +0x518 behind the global at 0x801A5B44. func_80010700 is intercepted with its three arguments recorded in order; both bl sites are decoded and asserted. The object block and the recorded calls are compared in full. Branch counts: " + json.dumps(branches) + ".",
        "dependencies": [
            {"name": "func_80010700", "address": hex(CALLEE), "treatment": "decoded from DOL bl at 0x8001FD24 and 0x8001FD44; intercepted; three arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8001fc80.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8001FC80 whole-routine comparisons; branches {branches}")


if __name__ == "__main__":
    main()
