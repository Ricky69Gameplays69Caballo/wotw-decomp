"""Differentially verify the whole original routine func_800B8248 (texture copy setup through GX) against the pristine DOL.

func_800B7F84 (gate), func_800B65EC (record query) and six GX routines are intercepted at their call boundaries. Every call
site is decoded from the DOL and asserted: 0x800B8254 (gate), 0x800B8270 and 0x800B82CC (GXSetCopyFilter), 0x800B8284
(GXSetTexCopySrc), 0x800B8298 (GXSetTexCopyDst), 0x800B82AC (GXCopyTex), 0x800B82B0 (GXPixModeSync), 0x800B82B4 (func_800B65EC) and
0x800B82D0 (GXInvalidateTexAll). The gate is scripted zero or nonzero; the record pointer is a fixture object. GXCopyTex is
recorded with two arguments, as the original passes it. The recorded calls and the two fixture globals are compared in full.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_6, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800B8248"
START = 0x800B8248
GATE, RECORD = 0x800B7F84, 0x800B65EC
SET_COPY_FILTER, SET_TEX_COPY_SRC, SET_TEX_COPY_DST = 0x800A6684, 0x800A60AC, 0x800A615C
COPY_TEX, PIXEL_SYNC, INVALIDATE = 0x800A6A08, 0x800A5964, 0x800A7B34
CALLS = {0x800B8254: GATE, 0x800B8270: SET_COPY_FILTER, 0x800B82CC: SET_COPY_FILTER, 0x800B8284: SET_TEX_COPY_SRC,
    0x800B8298: SET_TEX_COPY_DST, 0x800B82AC: COPY_TEX, 0x800B82B0: PIXEL_SYNC, 0x800B82B4: RECORD,
    0x800B82D0: INVALIDATE}
WORD_GLOBAL, BYTE_GLOBAL = 0x801887F0, 0x801F7A83
RECORD_OBJECT, RECORD_SIZE = 0x81130100, 0x80
REPORT = ROOT / "build/research/whole-routine-func-800b8248-verification.json"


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

    def hook(cpu, address, size, data):
        registers = [cpu.reg_read(UC_PPC_REG_0 + 3 + i) for i in range(4)]
        if address == GATE:
            state["events"].append(("gate",))
            cpu.reg_write(UC_PPC_REG_3, state["gate"])
        elif address == RECORD:
            state["events"].append(("record",))
            cpu.reg_write(UC_PPC_REG_3, RECORD_OBJECT)
        elif address == SET_COPY_FILTER:
            state["events"].append(("copy_filter", *registers))
        elif address == SET_TEX_COPY_SRC:
            state["events"].append(("tex_copy_src", *registers))
        elif address == SET_TEX_COPY_DST:
            state["events"].append(("tex_copy_dst", *registers))
        elif address == COPY_TEX:
            state["events"].append(("copy_tex", registers[0], registers[1]))
        elif address == PIXEL_SYNC:
            state["events"].append(("pixel_sync",))
        elif address == INVALIDATE:
            state["events"].append(("invalidate",))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x8248)
    cases = []
    for _ in range(96):
        gate = 0 if rng.random() < 0.3 else rng.choice([1, 2, rng.getrandbits(32) | 1])
        cases.append((gate, rng.getrandbits(32), rng.getrandbits(8), rng.getrandbits(32)))

    def run(machine, start, gate, word, byte, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        state["gate"] = gate
        cpu.mem_write(WORD_GLOBAL, word.to_bytes(4, "big"))
        cpu.mem_write(BYTE_GLOBAL, bytes([byte]))
        cpu.mem_write(RECORD_OBJECT, bytes(local.getrandbits(8) for _ in range(RECORD_SIZE)))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(WORD_GLOBAL, 4)), bytes(cpu.mem_read(BYTE_GLOBAL, 1)),
            bytes(cpu.mem_read(RECORD_OBJECT, RECORD_SIZE)))

    branches = {"gated_off": 0, "gated_on": 0}
    for index_case, (gate, word, byte, seed) in enumerate(cases):
        expected = run(original, START, gate, word, byte, seed)
        actual = run(candidate, candidate.symbols[NAME], gate, word, byte, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "gate": gate, "expected": expected[0], "actual": actual[0]})
        branches["gated_on" if gate != 0 else "gated_off"] += 1

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B8248: 96 cases with the gate zero (about 30%) or nonzero, random global words and bytes, and a fixture record. func_800B7F84, func_800B65EC and six GX routines are intercepted; every call site is decoded from the DOL and asserted; the ordered recorded calls, the two globals and the record are compared. GXCopyTex is compared with its two arguments. Branch counts: " + json.dumps(branches) + ".",
        "dependencies": [
            {"name": "func_800B7F84", "address": hex(GATE), "treatment": "decoded from DOL bl at 0x800B8254; intercepted; scripted gate"},
            {"name": "func_800B65EC", "address": hex(RECORD), "treatment": "decoded from DOL bl at 0x800B82B4; intercepted; returns fixture record"},
            {"name": "GXSetCopyFilter", "address": hex(SET_COPY_FILTER), "treatment": "SDK; decoded from DOL bl at 0x800B8270 and 0x800B82CC; intercepted; four arguments"},
            {"name": "GXSetTexCopySrc", "address": hex(SET_TEX_COPY_SRC), "treatment": "SDK; decoded from DOL bl at 0x800B8284; intercepted; four arguments"},
            {"name": "GXSetTexCopyDst", "address": hex(SET_TEX_COPY_DST), "treatment": "SDK; decoded from DOL bl at 0x800B8298; intercepted; four arguments"},
            {"name": "GXCopyTex", "address": hex(COPY_TEX), "treatment": "SDK; decoded from DOL bl at 0x800B82AC; intercepted; two arguments"},
            {"name": "GXPixModeSync", "address": hex(PIXEL_SYNC), "treatment": "SDK; decoded from DOL bl at 0x800B82B0; intercepted"},
            {"name": "GXInvalidateTexAll", "address": hex(INVALIDATE), "treatment": "SDK; decoded from DOL bl at 0x800B82D0; intercepted"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b8248.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B8248 whole-routine comparisons; branches {branches}")


if __name__ == "__main__":
    main()
