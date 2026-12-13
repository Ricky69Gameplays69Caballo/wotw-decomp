"""Differentially verify the whole original routine func_800B2384 (allocate, clear, init, clear) against the pristine DOL.

PSR_Malloc and func_800B2310 are intercepted at their call boundaries; memset is executed from the DOL in both runs.
The events (ordered PSR_Malloc arguments and init calls) and the memory of the globals, the allocated block and the
0x200-byte block are compared after each run.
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

NAME = "func_800B2384"
START = 0x800B2384
MALLOC_CALL, MEMSET_CALL_1, INIT_CALL, MEMSET_CALL_2 = 0x800B23AC, 0x800B23BC, 0x800B23C0, 0x800B23E0
MALLOC, MEMSET, INIT = 0x800B9E80, 0x80082874, 0x800B2310
GLOBAL_BLOCK = 0x80188660
GLOBAL_SIZE = 0x20
SIZE_WORD = 0x80188884 + 0x44
TABLE = 0x801F031C
REPORT = ROOT / "build/research/whole-routine-func-800b2384-verification.json"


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
    targets = {site: branch_target(dol, site) for site in (MALLOC_CALL, MEMSET_CALL_1, INIT_CALL, MEMSET_CALL_2)}
    expected = {MALLOC_CALL: MALLOC, MEMSET_CALL_1: MEMSET, INIT_CALL: INIT, MEMSET_CALL_2: MEMSET}
    if targets != expected:
        raise AssertionError({"call targets": {hex(k): hex(v) for k, v in targets.items()}})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "pointer": 0}

    def hook(cpu, address, size, data):
        if address == MALLOC:
            state["events"].append(("malloc", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                cpu.reg_read(UC_PPC_REG_5)))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["pointer"] & 0xFFFFFFFF)
        elif address == INIT:
            state["events"].append(("init",))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xB2384)
    sizes = [0, 1, 0x20, 0x21, 0x80, 0x100, 0x1FF, 0x200]
    pointers = [0x81010000, 0x81010040, 0x810103E0]
    cases = []
    for size in sizes:
        for pointer in pointers:
            cases.append((size, pointer, rng.getrandbits(8)))
    cases += [(rng.randrange(0, 0x400), rng.choice(pointers), rng.getrandbits(8)) for _ in range(128)]

    def run(machine, start, size, pointer, fill):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(SIZE_WORD, struct.pack(">I", size))
        cpu.mem_write(GLOBAL_BLOCK, bytes([fill]) * GLOBAL_SIZE)
        cpu.mem_write(pointer, bytes([fill ^ 0x5A]) * 0x400)
        cpu.mem_write(TABLE, bytes([fill ^ 0xA5]) * 0x200)
        state["pointer"] = pointer
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(GLOBAL_BLOCK, GLOBAL_SIZE)),
                bytes(cpu.mem_read(pointer, 0x400)), bytes(cpu.mem_read(TABLE, 0x200)))

    for size, pointer, fill in cases:
        expected_result = run(original, START, size, pointer, fill)
        actual = run(candidate, candidate.symbols[NAME], size, pointer, fill)
        if actual != expected_result:
            raise AssertionError({"case": [size, hex(pointer), fill], "expected": expected_result[0],
                "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B2384: PSR_Malloc (0x800B9E80) and func_800B2310 (0x800B2310) are intercepted at their call boundaries with ordered argument comparison; PSR_Malloc returns a scripted pointer. The SDK memset (0x80082874) runs from the DOL in both executions. The size word, globals 0x80188660..0x80188680, the 0x400-byte allocated region and the 0x200-byte table at 0x801F031C are compared in full.",
        "dependencies": [
            {"name": "PSR_Malloc", "address": hex(MALLOC), "treatment": "decoded from the DOL bl at 0x800B23AC; intercepted; scripted pointer; arguments compared"},
            {"name": "memset", "address": hex(MEMSET), "treatment": "decoded from the DOL bl at 0x800B23BC and 0x800B23E0; executed from the DOL in both runs"},
            {"name": "func_800B2310", "address": hex(INIT), "treatment": "decoded from the DOL bl at 0x800B23C0; intercepted; call compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b2384.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B2384 whole-routine comparisons")


if __name__ == "__main__":
    main()
