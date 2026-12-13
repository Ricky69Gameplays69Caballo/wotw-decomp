"""Differentially verify the whole original routine func_800B4048 (allocate and clear a per-entry table) against the
pristine DOL.

PSR_Malloc, func_800B3F54 and func_800B4018 are intercepted at their call boundaries; the allocator returns a scripted
pointer into a RAM region. The SDK memset runs from the DOL. The ordered events, the global words and the allocated
region are compared in full.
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

NAME = "func_800B4048"
START = 0x800B4048
CALLS = {0x800B4080: 0x800B9E80, 0x800B4094: 0x80082874, 0x800B40A8: 0x800B3F54, 0x800B40AC: 0x800B4018}
COUNT = 0x801888E8
POINTER = 0x801886B8
RAM_POINTER = 0x81040000
REGION = 0x300
REPORT = ROOT / "build/research/whole-routine-func-800b4048-verification.json"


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
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == 0x800B9E80:
            state["events"].append(("malloc", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                cpu.reg_read(UC_PPC_REG_5)))
            cpu.reg_write(UC_PPC_REG_0 + 3, RAM_POINTER)
        elif address == 0x800B3F54:
            state["events"].append(("init_object",))
        elif address == 0x800B4018:
            state["events"].append(("finish",))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xB4048)
    cases = [(count, flag, rng.getrandbits(32)) for count in range(0, 9) for flag in (0, 1)]
    cases += [(rng.randrange(0, 9), rng.choice([0, 1, rng.getrandbits(32)]), rng.getrandbits(32)) for _ in range(64)]

    def run(machine, start, count, flag, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(RAM_POINTER, bytes(local.getrandbits(8) for _ in range(REGION)))
        cpu.mem_write(COUNT, struct.pack(">I", count))
        cpu.mem_write(0x801886C0, struct.pack(">I", flag))
        cpu.mem_write(0x801886BC, struct.pack(">I", local.getrandbits(32)))
        cpu.mem_write(POINTER, struct.pack(">I", local.getrandbits(32)))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(0x801886B8, 8)), bytes(cpu.mem_read(0x801886C0, 4)),
                bytes(cpu.mem_read(RAM_POINTER, REGION)))

    for index, (count, flag, seed) in enumerate(cases):
        # The count and flag are set per case; the random global 0x801886BC is cleared by the routine.
        expected = run(original, START, count, flag, seed)
        actual = run(candidate, candidate.symbols[NAME], count, flag, seed)
        if actual != expected:
            raise AssertionError({"case": index, "count": count, "flag": flag, "expected": expected[0],
                "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B4048: count 0 to 8 with flag 0 and 1 plus random cases. PSR_Malloc (0x800B9E80) returns a scripted RAM pointer; its size, alignment and flag arguments are compared. The SDK memset runs from the DOL. func_800B3F54 and func_800B4018 are intercepted with call ordering compared. The stored pointer, the flag, the cleared word and the 0x300-byte allocated region are compared.",
        "dependencies": [
            {"name": "PSR_Malloc", "address": hex(0x800B9E80), "treatment": "decoded from the DOL bl at 0x800B4080; intercepted; scripted pointer; arguments compared"},
            {"name": "memset", "address": hex(0x80082874), "treatment": "decoded from the DOL bl at 0x800B4094; executed from the DOL"},
            {"name": "func_800B3F54", "address": hex(0x800B3F54), "treatment": "decoded from the DOL bl at 0x800B40A8; intercepted; call compared"},
            {"name": "func_800B4018", "address": hex(0x800B4018), "treatment": "decoded from the DOL bl at 0x800B40AC; intercepted; call compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b4048.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B4048 whole-routine comparisons")


if __name__ == "__main__":
    main()
