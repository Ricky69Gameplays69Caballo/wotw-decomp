"""Differentially verify the whole original routine func_800C5264 (guarded 64-entry table scan) against the pristine DOL.

func_800C5384 and func_800CA394 are intercepted at their call boundaries with scripted results; their arguments are
recorded in order. The table region (0x80204E20..0x80208000) is randomized (entry first words drawn from {0,1,2,3}) and
compared in full after each run.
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

NAME = "func_800C5264"
START = 0x800C5264
CALLS = {0x800C5278: 0x800C5384, 0x800C52BC: 0x800CA394}
GATE, WORKER = 0x800C5384, 0x800CA394
TABLE_START, TABLE_END = 0x80204E20, 0x80208000
REPORT = ROOT / "build/research/whole-routine-func-800c5264-verification.json"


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
    state = {"events": [], "gate": 0, "worker": []}

    def hook(cpu, address, size, data):
        if address == GATE:
            state["events"].append(("gate", cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["gate"] & 0xFFFFFFFF)
        elif address == WORKER:
            value = state["worker"].pop(0) if state["worker"] else 0
            state["events"].append(("worker", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                cpu.reg_read(UC_PPC_REG_5), value))
            cpu.reg_write(UC_PPC_REG_0 + 3, value)
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xC5264)
    cases = []
    for _ in range(96):
        gate = rng.choice([0, 0x3D090, 0x3D091, 0xFFFFFFFF, rng.randrange(0, 0x40000)])
        worker = [rng.choice([0, 0, 0, 1, 0x7F]) for _ in range(rng.randrange(0, 4))]
        seed = rng.getrandbits(32)
        cases.append((gate, worker, seed))

    def run(machine, start, gate, worker, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        table = bytearray(local.getrandbits(8) for _ in range(TABLE_END - TABLE_START))
        for k in range(64):
            entry_offset = (0x80204EA4 + k * 0x98) - TABLE_START
            if 0 <= entry_offset < len(table) - 4:
                struct.pack_into(">I", table, entry_offset, local.choice([0, 1, 2, 3]))
        cpu.mem_write(TABLE_START, bytes(table))
        state["gate"] = gate
        state["worker"] = list(worker)
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(TABLE_START, TABLE_END - TABLE_START)))

    for index, (gate, worker, seed) in enumerate(cases):
        expected = run(original, START, gate, worker, seed)
        actual = run(candidate, candidate.symbols[NAME], gate, worker, seed)
        if actual != expected:
            raise AssertionError({"case": index, "gate": hex(gate), "expected": expected[0],
                "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C5264: 96 cases with gate results at, above and below 0x3D090 and scripted worker results (zero or nonzero, which stops the scan). func_800C5384 (gate) and func_800CA394 (worker) are intercepted; their arguments and the ordered calls are compared. The 0x3DBC0-byte table region (0x80204E20 onward) is compared in full.",
        "dependencies": [
            {"name": "func_800C5384", "address": hex(GATE), "treatment": "decoded from the DOL bl at 0x800C5278; intercepted; scripted result"},
            {"name": "func_800CA394", "address": hex(WORKER), "treatment": "decoded from the DOL bl at 0x800C52BC; intercepted; scripted result; arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c5264.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C5264 whole-routine comparisons")


if __name__ == "__main__":
    main()
