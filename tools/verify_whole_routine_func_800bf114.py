"""Differentially verify the whole original routine func_800BF114 (three-word copy and per-entry call loop) against the
pristine DOL.

func_800BF4F8 (object source) is intercepted with a scripted pointer or null. func_800C59C0 is intercepted; its entry and
source-pointer arguments are recorded in order. The source triple (12 bytes), the object block (0x200 bytes) and the
counts are randomized; counts are limited to 0..255 (larger counts never terminate in the original).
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

NAME = "func_800BF114"
START = 0x800BF114
CALLS = {0x800BF128: 0x800BF4F8, 0x800BF170: 0x800C59C0}
GET_OBJECT, SETTER = 0x800BF4F8, 0x800C59C0
OBJECT, OBJECT_SIZE = 0x81100000, 0x200
SOURCE = 0x81101000
REPORT = ROOT / "build/research/whole-routine-func-800bf114-verification.json"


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
    state = {"events": [], "object": 0}

    def hook(cpu, address, size, data):
        if address == GET_OBJECT:
            state["events"].append(("get_object",))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["object"] & 0xFFFFFFFF)
        elif address == SETTER:
            state["events"].append(("setter", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xBF114)
    cases = []
    for _ in range(96):
        count = rng.choice([0, 1, 2, 5, 0x80, 0xFF, rng.randrange(0, 40)])
        use_object = rng.random() < 0.9
        seed = rng.getrandbits(32)
        cases.append((count, use_object, seed))

    def run(machine, start, count, use_object, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        block = bytearray(local.getrandbits(8) for _ in range(OBJECT_SIZE))
        struct.pack_into(">I", block, 0x6C, count)
        cpu.mem_write(OBJECT, bytes(block))
        cpu.mem_write(SOURCE, bytes(local.getrandbits(8) for _ in range(12)))
        state["object"] = OBJECT if use_object else 0
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_4, SOURCE)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=200000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(OBJECT, OBJECT_SIZE)), bytes(cpu.mem_read(SOURCE, 12)))

    for index, (count, use_object, seed) in enumerate(cases):
        expected = run(original, START, count, use_object, seed)
        actual = run(candidate, candidate.symbols[NAME], count, use_object, seed)
        if actual != expected:
            raise AssertionError({"case": index, "count": count, "use_object": use_object,
                "expected": expected[0][:3], "actual": actual[0][:3]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800BF114: 96 cases with counts 0 to 0xFF and a null object source in about 10% of cases. func_800BF4F8 is intercepted; func_800C59C0 is intercepted with its entry and source-pointer arguments compared in order. The three-word copy into the object (+0x190..+0x198), the 0x200-byte object block and the 12-byte source are compared in full.",
        "dependencies": [
            {"name": "func_800BF4F8", "address": hex(GET_OBJECT), "treatment": "decoded from the DOL bl at 0x800BF128; intercepted; scripted object pointer or null"},
            {"name": "func_800C59C0", "address": hex(SETTER), "treatment": "decoded from the DOL bl at 0x800BF170; intercepted; arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800bf114.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800BF114 whole-routine comparisons")


if __name__ == "__main__":
    main()
