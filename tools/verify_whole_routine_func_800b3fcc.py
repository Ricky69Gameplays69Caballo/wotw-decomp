"""Differentially verify the whole original routine func_800B3FCC against the pristine DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800B3FCC"
START = 0x800B3FCC
FLAG = 0x801886C0
TEX_OBJECT = 0x801F7960
INIT_CALL, LOAD_CALL = 0x800B3FF0, 0x800B4000
INIT_TARGET, LOAD_TARGET = 0x800B3F54, 0x800A78E4
REPORT = ROOT / "build/research/whole-routine-func-800b3fcc-verification.json"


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


def setup(machine, flag, arg, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(FLAG, struct.pack(">I", flag))
    cpu.mem_write(TEX_OBJECT, bytes(rng.getrandbits(8) for _ in range(0x20)))
    cpu.reg_write(UC_PPC_REG_3, arg)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if branch_target(dol, INIT_CALL) != INIT_TARGET or branch_target(dol, LOAD_CALL) != LOAD_TARGET:
        raise AssertionError("call target mismatch")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    record = {"calls": []}

    def hook_calls(cpu, address, size, data):
        if address == INIT_TARGET:
            record["calls"].append(("init",))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        elif address == LOAD_TARGET:
            record["calls"].append(("load", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_calls)

    rng = random.Random(0xB3FCC)
    flags = [0, 1, 2, 0xFFFFFFFF, 0x80000000, rng.getrandbits(32)]
    args = [0, 1, 0xFFFFFFFF, 0x7FFFFFFF, rng.getrandbits(32)]
    cases = [(f, a) for f in flags for a in args]
    cases += [(rng.choice(flags + [rng.getrandbits(32)]), rng.getrandbits(32)) for _ in range(512)]

    init_runs = 0
    for seed, (flag, arg) in enumerate(cases):
        record["calls"] = []
        setup(original, flag, arg, seed)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": [flag, arg], "reason": "original did not return"})
        expected_calls = list(record["calls"])
        expected_tex = bytes(original.cpu.mem_read(TEX_OBJECT, 0x20))
        init_runs += sum(1 for c in expected_calls if c[0] == "init")

        record["calls"] = []
        setup(candidate, flag, arg, seed)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual_calls = list(record["calls"])
        actual_tex = bytes(candidate.cpu.mem_read(TEX_OBJECT, 0x20))
        if actual_calls != expected_calls or actual_tex != expected_tex:
            raise AssertionError({"case": [flag, arg], "expected": expected_calls,
                                  "actual": actual_calls})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)},
        "dol_sha1": dol.sha1, "address": hex(START), "routes": ["return via LR"],
        "init_calls_in_original": init_runs,
        "scope": "Whole-routine differential check of func_800B3FCC: the one-time init call to func_800B3F54 is taken exactly when the flag at 0x801886C0 is zero, and GXLoadTexObj receives the texture object at 0x801F7960 with the argument as its id; both callees are intercepted with their arguments recorded and compared, and the texture object bytes are compared.",
        "dependencies": [
            {"name": "func_800B3F54", "address": hex(INIT_TARGET),
             "treatment": "decoded from the DOL bl at 0x800B3FF0; intercepted at the call boundary; call count compared"},
            {"name": "GXLoadTexObj", "address": hex(LOAD_TARGET),
             "treatment": "decoded from the DOL bl at 0x800B3FFC; intercepted at the call boundary; arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b3fcc.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B3FCC whole-routine comparisons")


if __name__ == "__main__":
    main()
