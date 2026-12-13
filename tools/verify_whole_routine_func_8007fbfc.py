"""Differentially verify the whole original routine func_8007FBFC (device handshake loops) against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_8007FBFC"
START = 0x8007FBFC
CALLS = {
    0x8007FC0C: 0x8007FAB4,  # void
    0x8007FC10: 0x8007FB1C,  # status
    0x8007FC1C: 0x8007FAE0,  # void
    0x8007FC20: 0x8007FB1C,  # status
    0x8007FC2C: 0x8007FAE0,  # void
    0x8007FC34: 0x8007FB5C,  # argument 2
}
STATUS = 0x8007FB1C
REPORT = ROOT / "build/research/whole-routine-func-8007fbfc-verification.json"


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


def setup(machine):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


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
    state = {"script": [], "events": []}
    targets = {v: k for k, v in CALLS.items()}

    def hook(cpu, address, size, data):
        if address not in targets:
            return
        target = address
        if target == 0x8007FB1C:
            if not state["script"]:
                raise AssertionError("status script exhausted")
            value = state["script"].pop(0)
            state["events"].append(("status", value))
            cpu.reg_write(UC_PPC_REG_0 + 3, value & 0xFFFFFFFF)
        elif target == 0x8007FB5C:
            state["events"].append(("arg", cpu.reg_read(UC_PPC_REG_0 + 3)))
        elif target == 0x8007FAB4:
            state["events"].append(("init",))
        else:
            state["events"].append(("tail",))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for m in (original, candidate):
        m.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x7FBFC)
    cases = []
    for _ in range(96):
        zeros = rng.randrange(0, 4)
        first = rng.choice([rng.randrange(1, 256), 0x55, 0xFE, 0x100 + rng.getrandbits(8)])
        ffs = rng.randrange(0, 4)
        last = rng.choice([0, 1, 0xFE, 0x100, rng.getrandbits(32)])
        script = [0] * zeros + [first] + [0xFF] * ffs + [last]
        cases.append(script)

    for script in cases:
        state["script"] = list(script)
        state["events"] = []
        setup(original)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=200000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"script": script, "reason": "original did not return"})
        if state["script"]:
            raise AssertionError({"script": script, "reason": "original left unused script values"})
        expected = list(state["events"])

        state["script"] = list(script)
        state["events"] = []
        setup(candidate)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=200000)
        if state["script"]:
            raise AssertionError({"script": script, "reason": "candidate left unused script values"})
        actual = list(state["events"])
        if actual != expected:
            raise AssertionError({"script": script, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8007FBFC: the init call, the status-polling loop (until nonzero), the 0xFF-polling loop, the final command and the argument 2 are compared as an ordered event sequence for scripted status values. All device routines are intercepted at their call boundaries and the status routine returns scripted values in both executions.",
        "dependencies": [
            {"name": "func_8007FAB4", "address": "0x8007fab4", "treatment": "decoded from the DOL bl at 0x8007FC0C; intercepted; event compared"},
            {"name": "func_8007FB1C", "address": "0x8007fb1c", "treatment": "decoded from the DOL bl at 0x8007FC10 and 0x8007FC20; intercepted; scripted return value"},
            {"name": "func_8007FAE0", "address": "0x8007fae0", "treatment": "decoded from the DOL bl at 0x8007FC1C and 0x8007FC2C; intercepted; event compared"},
            {"name": "func_8007FB5C", "address": "0x8007fb5c", "treatment": "decoded from the DOL bl at 0x8007FC34; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8007fbfc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8007FBFC whole-routine comparisons")


if __name__ == "__main__":
    main()
