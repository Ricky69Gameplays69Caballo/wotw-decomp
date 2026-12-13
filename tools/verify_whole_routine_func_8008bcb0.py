"""Differentially verify the whole original routine func_8008BCB0 (interrupt-disabled MMIO halfword clear) against the
pristine DOL.

OSDisableInterrupts, ICFlashInvalidate and func_8008BC40 are intercepted at their call boundaries; their call order and
the argument passed to func_8008BC40 are compared. The hardware page at 0xCC000000 is mapped as ordinary memory and the
halfword at 0xCC002002 is compared as memory only; its hardware effect is not modeled.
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

NAME = "func_8008BCB0"
START = 0x8008BCB0
CALLS = {0x8008BCC4: 0x8008B060, 0x8008BCD8: 0x80089E0C, 0x8008BCE0: 0x8008BC40}
DISABLE, ICFLASH, BC40 = 0x8008B060, 0x80089E0C, 0x8008BC40
HW_BASE, HW_SIZE = 0xCC000000, 0x10000
WINDOW = 0xCC002000
REPORT = ROOT / "build/research/whole-routine-func-8008bcb0-verification.json"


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
        machine.cpu.mem_map(HW_BASE, HW_SIZE)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == DISABLE:
            cpu.reg_write(UC_PPC_REG_0 + 3, 0x2000)
            state["events"].append(("disable",))
        elif address == ICFLASH:
            state["events"].append(("icflash",))
        elif address == BC40:
            state["events"].append(("bc40", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8BCB0)
    cases = [rng.getrandbits(32) for _ in range(64)] + [0, 1, 0x1FFFFFFF, 0x20000000, 0xFFFFFFFF]

    def run(machine, start, argument, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(WINDOW, bytes(local.getrandbits(8) for _ in range(8)))
        cpu.reg_write(UC_PPC_REG_3, argument)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(WINDOW, 8)))

    for index, argument in enumerate(cases):
        seed = index * 7919 + 1
        expected = run(original, START, argument, seed)
        actual = run(candidate, candidate.symbols[NAME], argument, seed)
        if actual != expected:
            raise AssertionError({"argument": hex(argument), "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_8008BCB0: OSDisableInterrupts (0x8008B060, fixed return), ICFlashInvalidate (0x80089E0C) and func_8008BC40 (0x8008BC40) are intercepted with ordered calls and the func_8008BC40 argument (argument << 3) compared. The halfword at 0xCC002002 (page mapped as ordinary memory) is compared. MMIO and cache hardware effects are not modeled; the interrupt state is not restored by the original and is not restored here.",
        "dependencies": [
            {"name": "OSDisableInterrupts", "address": hex(DISABLE), "treatment": "decoded from the DOL bl at 0x8008BCC4; intercepted; fixed return value"},
            {"name": "ICFlashInvalidate", "address": hex(ICFLASH), "treatment": "decoded from the DOL bl at 0x8008BCD8; intercepted; call order compared"},
            {"name": "func_8008BC40", "address": hex(BC40), "treatment": "decoded from the DOL bl at 0x8008BCE0; intercepted; argument compared"},
            {"name": "hardware page 0xCC000000", "address": hex(HW_BASE), "treatment": "mapped as ordinary memory; MMIO effects not modeled"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_8008bcb0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_8008BCB0 whole-routine comparisons")


if __name__ == "__main__":
    main()
