"""Differentially verify the whole original routine func_8007FC4C (device handshake plus register writes) against the DOL.

The hardware page at 0xCC000000 is mapped as ordinary memory in both executions, so the register writes are
checked as memory effects only; their hardware behavior is not modeled.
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

NAME = "func_8007FC4C"
START = 0x8007FC4C
CALLS = {0x8007FC64: 0x8007FAE0, 0x8007FC68: 0x8007FB1C, 0x8007FC74: 0x8007FAE0,
         0x8007FC78: 0x8007FB1C, 0x8007FC84: 0x8007FAE0}
STATUS, VOID = 0x8007FB1C, 0x8007FAE0
HW_BASE, HW_SIZE = 0xCC000000, 0x10000
HW_WINDOW = (0xCC006828, 0x10)
REPORT = ROOT / "build/research/whole-routine-func-8007fc4c-verification.json"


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
            raise AssertionError({"call target mismatch": hex(site)})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    for machine in (original, candidate):
        machine.cpu.mem_map(HW_BASE, HW_SIZE)
    state = {"script": [], "events": []}
    by_target = {}
    for site, target in CALLS.items():
        by_target.setdefault(target, []).append(site)

    def hook(cpu, address, size, data):
        if address == STATUS:
            value = state["script"].pop(0) if state["script"] else 0
            state["events"].append(("status", value))
            cpu.reg_write(UC_PPC_REG_0 + 3, value & 0xFFFFFFFF)
        elif address == VOID:
            state["events"].append(("void",))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x7FC4C)
    cases = []
    for _ in range(96):
        zeros = rng.randrange(0, 4)
        first = rng.choice([rng.randrange(1, 256), 0x55, 0xFE, 0x100 + rng.getrandbits(8)])
        ffs = rng.randrange(0, 4)
        last = rng.choice([0, 1, 0xFE, 0x100, rng.getrandbits(32)])
        script = [0] * zeros + [first] + [0xFF] * ffs + [last]
        a, b = rng.getrandbits(32), rng.getrandbits(32)
        hw = bytes(rng.getrandbits(8) for _ in range(HW_WINDOW[1]))
        cases.append((script, a, b, hw))

    def run(machine, name_start, script, a, b, hw):
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(HW_WINDOW[0], hw)
        cpu.reg_write(UC_PPC_REG_3, a)
        cpu.reg_write(UC_PPC_REG_4, b)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["script"] = list(script)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(name_start, STOP, count=200000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        if state["script"]:
            raise AssertionError({"reason": "unused script values"})
        return (list(state["events"]), bytes(cpu.mem_read(HW_WINDOW[0], HW_WINDOW[1])))

    for script, a, b, hw in cases:
        expected = run(original, START, script, a, b, hw)
        actual = run(candidate, candidate.symbols[NAME], script, a, b, hw)
        if actual != expected:
            raise AssertionError({"script": script, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8007FC4C: the handshake (one void call, a wait for a nonzero status, a loop while the status is 0xFF, a final void call) is compared as an ordered event sequence for scripted statuses; then the window 0xCC006828..0xCC006838 (mapped as ordinary memory in both executions) is compared after the writes of a, b, 3 and the bit set 0xC. The hardware effects of these register writes are not modeled.",
        "dependencies": [
            {"name": "func_8007FAE0", "address": hex(VOID), "treatment": "decoded from the DOL bl sites; intercepted; event compared"},
            {"name": "func_8007FB1C", "address": hex(STATUS), "treatment": "decoded from the DOL bl sites; intercepted; scripted return value"},
            {"name": "hardware page 0xCC000000", "address": hex(HW_BASE), "treatment": "mapped as ordinary memory in both executions; register writes compared as memory only"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8007fc4c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8007FC4C whole-routine comparisons")


if __name__ == "__main__":
    main()
