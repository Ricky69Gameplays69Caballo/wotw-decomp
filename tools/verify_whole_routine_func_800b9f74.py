"""Differentially verify the whole original routine func_800B9F74 (guarded allocation and texture-object setup) against
the pristine DOL.

func_800B9F2C (size source), PSR_Malloc, func_800B65EC (called twice) and GXInitTexObj are intercepted at their call
boundaries. Scripted results: func_800B9F2C returns a size; PSR_Malloc returns a RAM pointer; func_800B65EC returns two
RAM struct pointers in order. All call targets are decoded from the DOL and asserted. The flag word, the stored pointer
and the struct halfwords are compared, with the ordered call events and their arguments.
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

NAME = "func_800B9F74"
START = 0x800B9F74
CALLS = {0x800B9F94: 0x800B9F2C, 0x800B9FA0: 0x800B9E80, 0x800B9FB0: 0x800B65EC,
         0x800B9FB8: 0x800B65EC, 0x800B9FE0: 0x800A7350}
SIZE_FN, MALLOC, HELPER, GX = 0x800B9F2C, 0x800B9E80, 0x800B65EC, 0x800A7350
FLAG, POINTER_WORD, TEXOBJ = 0x8018896C, 0x801F7D60, 0x801F7D40
STRUCT_A, STRUCT_B, MALLOC_RESULT = 0x81070000, 0x81070100, 0x81080000
REPORT = ROOT / "build/research/whole-routine-func-800b9f74-verification.json"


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
    state = {"events": [], "size": 0, "helper": []}
    gx_regs = [UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_8,
               UC_PPC_REG_9, UC_PPC_REG_10]

    def hook(cpu, address, size, data):
        if address == SIZE_FN:
            state["events"].append(("size",))
            cpu.reg_write(UC_PPC_REG_0 + 3, state["size"])
        elif address == MALLOC:
            state["events"].append(("malloc", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                cpu.reg_read(UC_PPC_REG_5)))
            cpu.reg_write(UC_PPC_REG_0 + 3, MALLOC_RESULT)
        elif address == HELPER:
            value = state["helper"].pop(0)
            state["events"].append(("helper", value))
            cpu.reg_write(UC_PPC_REG_0 + 3, value)
        elif address == GX:
            state["events"].append(("gx",) + tuple(cpu.reg_read(r) for r in gx_regs))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xB9F74)
    cases = []
    for _ in range(96):
        flag = rng.choice([0, 1, 0xFFFFFFFF, rng.getrandbits(32)])
        size = rng.choice([0, 0x20, 0x100, rng.randrange(0, 0x4000)])
        seed = rng.getrandbits(32)
        cases.append((flag, size, seed))

    def run(machine, start, flag, size, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(FLAG, struct.pack(">I", flag))
        cpu.mem_write(POINTER_WORD, bytes(4))
        cpu.mem_write(TEXOBJ, bytes(local.getrandbits(8) for _ in range(0x40)))
        cpu.mem_write(STRUCT_A, bytes(local.getrandbits(8) for _ in range(0x10)))
        cpu.mem_write(STRUCT_B, bytes(local.getrandbits(8) for _ in range(0x10)))
        state["size"] = size
        state["helper"] = [STRUCT_A, STRUCT_B]
        state["events"] = []
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]), bytes(cpu.mem_read(FLAG, 4)), bytes(cpu.mem_read(POINTER_WORD, 4)),
                bytes(cpu.mem_read(TEXOBJ, 0x40)), bytes(cpu.mem_read(STRUCT_A, 0x10)),
                bytes(cpu.mem_read(STRUCT_B, 0x10)))

    for index, (flag, size, seed) in enumerate(cases):
        expected = run(original, START, flag, size, seed)
        actual = run(candidate, candidate.symbols[NAME], flag, size, seed)
        if actual != expected:
            raise AssertionError({"case": index, "flag": hex(flag), "size": size,
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800B9F74: flag zero and nonzero, sizes 0 to 0x4000. func_800B9F2C returns a scripted size; PSR_Malloc (0x800B9E80) returns a RAM pointer and its arguments (size, 0x20, 0) are compared; func_800B65EC (called twice) returns two scripted RAM structs; GXInitTexObj (0x800A7350) is intercepted with eight arguments compared. The flag, the stored pointer, the texture object block and both struct blocks are compared in full.",
        "dependencies": [
            {"name": "func_800B9F2C", "address": hex(SIZE_FN), "treatment": "decoded from the DOL bl at 0x800B9F94; intercepted; scripted size"},
            {"name": "PSR_Malloc", "address": hex(MALLOC), "treatment": "decoded from the DOL bl at 0x800B9FA0; intercepted; arguments compared"},
            {"name": "func_800B65EC", "address": hex(HELPER), "treatment": "decoded from the DOL bl at 0x800B9FB0 and 0x800B9FB8; intercepted; scripted struct pointers"},
            {"name": "GXInitTexObj", "address": hex(GX), "treatment": "decoded from the DOL bl at 0x800B9FE0; intercepted; eight arguments compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800b9f74.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800B9F74 whole-routine comparisons")


if __name__ == "__main__":
    main()
