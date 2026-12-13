"""Differentially verify the whole original routine func_800B9BD0 (GX clear and copy-out) against the pristine DOL.

Six callees are intercepted at their call boundaries: GXSetAlphaUpdate (0x800AA6AC), GXSetCopyClear (0x800A660C), the gate
func_800B7F84 (scripted), GXCopyDisp (0x800A68A0), GXDrawDone (0x800A58E4) and func_800B19B8. Each bl site is decoded from the DOL
and asserted (0x800B9BE4, 0x800B9C24, 0x800B9C28, 0x800B9C4C, 0x800B9C78 and 0x800B9C7C). The clear color is passed as the address of
a stack copy, so the interception records the copied word's contents rather than the stack address, which differs between the two
machines. The globals at 0x801F7A70 through 0x801F7A90 and 0x80188760 through 0x80188770 are randomized and compared in full, with
the recorded calls.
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

NAME = "func_800B9BD0"
START = 0x800B9BD0
ALPHA, CLEAR, GATE, DISP, DRAW, TAIL = 0x800AA6AC, 0x800A660C, 0x800B7F84, 0x800A68A0, 0x800A58E4, 0x800B19B8
CALLS = {0x800B9BE4: ALPHA, 0x800B9C24: CLEAR, 0x800B9C28: GATE, 0x800B9C4C: DISP, 0x800B9C78: DRAW, 0x800B9C7C: TAIL}
GLOBALS_A, GLOBALS_A_SIZE = 0x801F7A70, 0x20
GLOBALS_B, GLOBALS_B_SIZE = 0x80188760, 0x10
REPORT = ROOT / "build/research/whole-routine-func-800b9bd0-verification.json"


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
    state = {"events": [], "gate": 0}

    def in_stack(address):
        return STACK - 0x2000 <= address <= STACK + 0x2000

    def hook(cpu, address, size, data):
        r3 = cpu.reg_read(UC_PPC_REG_3)
        r4 = cpu.reg_read(UC_PPC_REG_4)
        if address == ALPHA:
            state["events"].append(("alpha", r3))
        elif address == CLEAR:
            contents = bytes(cpu.mem_read(r3, 4)) if in_stack(r3) else ("raw", r3)
            state["events"].append(("clear", contents, r4))
        elif address == GATE:
            state["events"].append(("gate",))
            cpu.reg_write(UC_PPC_REG_3, state["gate"])
        elif address == DISP:
            state["events"].append(("disp", r3, r4))
        elif address == DRAW:
            state["events"].append(("draw",))
        elif address == TAIL:
            state["events"].append(("tail",))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xB9BD0)
    cases = []
    for _ in range(96):
        gate = 0 if rng.random() < 0.4 else rng.getrandbits(32) | 1
        cases.append((gate, rng.getrandbits(32)))

    def run(machine, start, gate, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["gate"] = gate
        cpu.mem_write(GLOBALS_A, bytes(local.getrandbits(8) for _ in range(GLOBALS_A_SIZE)))
        cpu.mem_write(GLOBALS_B, bytes(local.getrandbits(8) for _ in range(GLOBALS_B_SIZE)))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(GLOBALS_A, GLOBALS_A_SIZE)),
            bytes(cpu.mem_read(GLOBALS_B, GLOBALS_B_SIZE)))

    branches = {"gate_zero": 0, "gate_nonzero": 0}
    for index_case, (gate, seed) in enumerate(cases):
        expected = run(original, START, gate, seed)
        actual = run(candidate, candidate.symbols[NAME], gate, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "gate": gate, "expected": expected[0], "actual": actual[0]})
        branches["gate_zero" if gate == 0 else "gate_nonzero"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B9BD0: 96 cases with the gate zero (about 40%) or nonzero and random global bytes and words. Six callees are intercepted with their bl sites decoded and asserted. The clear color is passed by stack address and is compared by the contents at that address. The two global blocks and the recorded calls are compared in full. Branch counts: " + json.dumps(branches) + ".",
        "dependencies": [
            {"name": "GXSetAlphaUpdate", "address": hex(ALPHA), "treatment": "SDK; decoded from DOL bl at 0x800B9BE4; intercepted"},
            {"name": "GXSetCopyClear", "address": hex(CLEAR), "treatment": "SDK; decoded from DOL bl at 0x800B9C24; intercepted; color compared by stack-copy contents"},
            {"name": "func_800B7F84", "address": hex(GATE), "treatment": "decoded from DOL bl at 0x800B9C28; intercepted; scripted gate"},
            {"name": "GXCopyDisp", "address": hex(DISP), "treatment": "SDK; decoded from DOL bl at 0x800B9C4C; intercepted; two arguments compared"},
            {"name": "GXDrawDone", "address": hex(DRAW), "treatment": "SDK; decoded from DOL bl at 0x800B9C78; intercepted"},
            {"name": "func_800B19B8", "address": hex(TAIL), "treatment": "decoded from DOL bl at 0x800B9C7C; intercepted"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b9bd0.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B9BD0 whole-routine comparisons; branches {branches}")


if __name__ == "__main__":
    main()
