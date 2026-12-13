"""Differentially verify the whole original routine func_8001FB50 (four-entry counter tally and status call) against the pristine DOL.

func_80010844 is intercepted at its call boundary; its two bl sites (0x8001FBF0 and 0x8001FC04) are decoded from the DOL and asserted.
The object block at 0x81130100 is randomized over the 0x3600 bytes covering every offset the routine reads. The status byte at +0xAC is 0 to 3, the four
entry status bytes at +0x2F28 + 0x90*i are 0 to 3, and the signed counter-index bytes at +0x3398 + 0x90*i are 0 to 3. The counter index
is restricted to 0..3: the original writes outside its counters for out-of-range indices, which the verifier cannot compare, so those
inputs are outside the verified set. The status byte, the whole object block and the recorded calls are compared in full.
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

NAME = "func_8001FB50"
START = 0x8001FB50
CALLEE = 0x80010844
CALL_SITES = [0x8001FBF0, 0x8001FC04]
OBJECT, OBJECT_SIZE = 0x81130100, 0x3600
REPORT = ROOT / "build/research/whole-routine-func-8001fb50-verification.json"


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
            state["events"].append(("call", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8001FB50)
    cases = []
    for _ in range(96):
        status = rng.choice([0, 1, 1, 2, 3])
        entry_status = [rng.choice([0, 1, 2, 2, 3]) for _ in range(4)]
        indices = [rng.choice([0, 1, 2, 3, 0, 1, 2, 3]) for _ in range(4)]
        if rng.random() < 0.5:
            indices = [rng.randrange(0, 4) for _ in range(4)]
        cases.append((status, entry_status, indices, rng.getrandbits(32)))

    def run(machine, start, status, entry_status, indices, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        block = bytearray(local.getrandbits(8) for _ in range(OBJECT_SIZE))
        block[0xAC] = status
        for entry in range(4):
            base = 0x90 * entry
            block[base + 0x2F28] = entry_status[entry]
            block[base + 0x3398] = indices[entry]
        cpu.mem_write(OBJECT, bytes(block))
        cpu.reg_write(UC_PPC_REG_3, OBJECT)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)))

    branches = {"early_return": 0, "pass": 0, "fail": 0}
    for index_case, (status, entry_status, indices, seed) in enumerate(cases):
        expected = run(original, START, status, entry_status, indices, seed)
        actual = run(candidate, candidate.symbols[NAME], status, entry_status, indices, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "status": status, "expected": expected[0], "actual": actual[0]})
        if status > 1:
            branches["early_return"] += 1
        elif expected[0] and expected[0][0][2] == 0xAE:
            branches["pass"] += 1
        else:
            branches["fail"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8001FB50: 96 cases with the status byte 0 to 3 (above 1 returns early), entry status bytes 0 to 3, and counter-index bytes 0 to 3 (out-of-range indices are outside the verified set). The object block of 0x3600 bytes is randomized. func_80010844 is intercepted with its two arguments compared; both bl sites are decoded and asserted. The object block and the recorded calls are compared in full. Branch counts: " + json.dumps(branches) + ".",
        "dependencies": [
            {"name": "func_80010844", "address": hex(CALLEE), "treatment": "decoded from DOL bl at 0x8001FBF0 and 0x8001FC04; intercepted; two arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8001fb50.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8001FB50 whole-routine comparisons; branches {branches}")


if __name__ == "__main__":
    main()
