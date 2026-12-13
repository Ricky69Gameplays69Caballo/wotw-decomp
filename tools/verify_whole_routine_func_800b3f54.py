"""Differentially verify the whole original routine func_800B3F54 (texture-object setup) against the pristine DOL.

The SDK memset runs from the DOL in both executions. DCFlushRange and GXInitTexObj are intercepted at their call
boundaries; their ordered arguments are compared. The affected memory (the 32-byte source, the 0x40-byte texture
object area and the flag word) is compared after each run.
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

NAME = "func_800B3F54"
START = 0x800B3F54
MEMSET_CALL, FLUSH_CALL, GX_CALL = 0x800B3F74, 0x800B3F80, 0x800B3FA8
MEMSET, FLUSH, GX = 0x80082874, 0x80089D20, 0x800A7350
SOURCE, TEXOBJ, FLAG = 0x801F7940, 0x801F7960, 0x801886C0
REPORT = ROOT / "build/research/whole-routine-func-800b3f54-verification.json"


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
    targets = {site: branch_target(dol, site) for site in (MEMSET_CALL, FLUSH_CALL, GX_CALL)}
    if targets != {MEMSET_CALL: MEMSET, FLUSH_CALL: FLUSH, GX_CALL: GX}:
        raise AssertionError({"call targets": {hex(k): hex(v) for k, v in targets.items()}})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}
    gx_regs = [UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_8,
               UC_PPC_REG_9, UC_PPC_REG_10]

    def hook(cpu, address, size, data):
        if address == FLUSH:
            state["events"].append(("flush", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == GX:
            state["events"].append(("gx_init",) + tuple(cpu.reg_read(r) for r in gx_regs))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xB3F54)
    cases = [rng.getrandbits(32) for _ in range(64)]

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(SOURCE, bytes(local.getrandbits(8) for _ in range(0x20)))
        cpu.mem_write(TEXOBJ, bytes(local.getrandbits(8) for _ in range(0x40)))
        cpu.mem_write(FLAG, struct.pack(">I", local.getrandbits(32)))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        state["events"] = []
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(SOURCE, 0x20)), bytes(cpu.mem_read(TEXOBJ, 0x40)),
                bytes(cpu.mem_read(FLAG, 4)))

    for seed in cases:
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"seed": seed, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B3F54: the SDK memset (0x80082874) runs from the DOL; DCFlushRange (0x80089D20) and GXInitTexObj (0x800A7350) are intercepted with ordered argument comparison; the 32-byte source, the 64-byte texture object area and the flag word are compared in full. GX and cache effects are not modeled.",
        "dependencies": [
            {"name": "memset", "address": hex(MEMSET), "treatment": "decoded from the DOL bl at 0x800B3F74; executed from the DOL in both runs"},
            {"name": "DCFlushRange", "address": hex(FLUSH), "treatment": "decoded from the DOL bl at 0x800B3F80; intercepted; arguments compared"},
            {"name": "GXInitTexObj", "address": hex(GX), "treatment": "decoded from the DOL bl at 0x800B3FA8; intercepted; eight arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b3f54.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B3F54 whole-routine comparisons")


if __name__ == "__main__":
    main()
