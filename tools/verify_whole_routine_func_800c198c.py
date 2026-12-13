"""Differentially verify the whole original routine func_800C198C (memset, flush, lookup and ARQ post) against the pristine DOL.

The SDK memset runs from the DOL. DCFlushRange, func_800C0DE8, func_800C0D88 (scripted index) and ARQPostRequest are
intercepted at their call boundaries; each call's arguments are recorded in order. The argument buffer is compared in
full after each run.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_8, UC_PPC_REG_9, UC_PPC_REG_10, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C198C"
START = 0x800C198C
CALLS = {0x800C19B8: 0x80089D20, 0x800C19C4: 0x800C0DE8, 0x800C19C8: 0x800C0D88, 0x800C19F8: 0x8009B594,
         0x800C19AC: 0x80082874}
FLUSH, DE8, D88, ARQ = 0x80089D20, 0x800C0DE8, 0x800C0D88, 0x8009B594
REGS8 = [UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_8, UC_PPC_REG_9,
         UC_PPC_REG_10]
BUFFER, BUFFER_SIZE = 0x81100000, 0x100
REPORT = ROOT / "build/research/whole-routine-func-800c198c-verification.json"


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
    state = {"events": [], "index": 0}

    def hook(cpu, address, size, data):
        if address == FLUSH:
            state["events"].append(("flush", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == DE8:
            state["events"].append(("de8", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == D88:
            state["events"].append(("d88",))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["index"])
        elif address == ARQ:
            state["events"].append(("arq",) + tuple(cpu.reg_read(r) for r in REGS8))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xC198C)
    cases = []
    for _ in range(96):
        length = rng.choice([0, 1, 4, 31, 32, rng.randrange(0, 0x80)])
        index = rng.choice([0, 1, 7, 0x3F, rng.randrange(0, 64)])
        seed = rng.getrandbits(32)
        cases.append((length, index, seed))

    def run(machine, start, length, index, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(BUFFER, bytes(local.getrandbits(8) for _ in range(BUFFER_SIZE)))
        state["index"] = index
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_3, BUFFER)
        cpu.reg_write(UC_PPC_REG_4, 0x81100080)
        cpu.reg_write(UC_PPC_REG_5, length)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(BUFFER, BUFFER_SIZE)))

    for case_index, (length, index, seed) in enumerate(cases):
        expected = run(original, START, length, index, seed)
        actual = run(candidate, candidate.symbols[NAME], length, index, seed)
        if actual != expected:
            raise AssertionError({"case": case_index, "length": length, "index": index,
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C198C: 96 cases with lengths 0 to 0x7F and lookup indices 0 to 63. The SDK memset (0x80082874) runs from the DOL; DCFlushRange (0x80089D20), func_800C0DE8, func_800C0D88 (scripted index) and ARQPostRequest (0x8009B594) are intercepted with ordered calls and eight ARQ arguments compared. The argument buffer is compared in full. Cache and ARQ hardware effects are not modeled.",
        "dependencies": [
            {"name": "memset", "address": hex(0x80082874), "treatment": "decoded from the DOL bl at 0x800C19AC; executed from the DOL"},
            {"name": "DCFlushRange", "address": hex(FLUSH), "treatment": "decoded from the DOL bl at 0x800C19B8; intercepted; arguments compared"},
            {"name": "func_800C0DE8", "address": hex(DE8), "treatment": "decoded from the DOL bl at 0x800C19C4; intercepted; arguments compared"},
            {"name": "func_800C0D88", "address": hex(D88), "treatment": "decoded from the DOL bl at 0x800C19C8; intercepted; scripted index"},
            {"name": "ARQPostRequest", "address": hex(ARQ), "treatment": "decoded from the DOL bl at 0x800C19F8; intercepted; eight arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c198c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C198C whole-routine comparisons")


if __name__ == "__main__":
    main()
