"""Differentially verify the whole original routine func_800AD0EC (free-list carve) against the pristine DOL.

func_800ACFA8 (0x800ACFA8, decoded bl site 0x800AD114) is intercepted: its size argument and the preset value of the stack word it receives are
recorded, it writes a scripted mode (1, 2 or 3..9) through r4 and returns a scripted base pointer in mapped memory. Random sizes 1..64. The
return pointer's 0x800 bytes, the table words at 0x80188344 (0x100 bytes) and the recorded call are compared.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800AD0EC"
START = 0x800AD0EC
CALLEE, SITE = 0x800ACFA8, 0x800AD114
TABLE = 0x80188344
BASE = 0x80500000
REPORT = ROOT / "build/research/whole-routine-func-800ad0ec-verification.json"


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
    if branch_target(dol, SITE) != CALLEE:
        raise AssertionError({"call target": hex(branch_target(dol, SITE))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": [], "mode": 0, "base": 0}

    def hook(cpu, address, size, data):
        if address == CALLEE:
            pointer = cpu.reg_read(UC_PPC_REG_4)
            preset = struct.unpack(">I", bytes(cpu.mem_read(pointer, 4)))[0]
            state["events"].append((cpu.reg_read(UC_PPC_REG_3), preset))
            cpu.mem_write(pointer, struct.pack(">I", state["mode"]))
            cpu.reg_write(UC_PPC_REG_3, state["base"])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xAD0EC)
    cases = [rng.getrandbits(32) for _ in range(256)]

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(BASE, bytes(local.getrandbits(8) for _ in range(0x800)))
        cpu.mem_write(TABLE, bytes(local.getrandbits(8) for _ in range(0x100)))
        state["events"] = []
        state["mode"] = local.choice([1, 2, 2, 3, 4, 5, 9])
        state["base"] = BASE + local.randrange(0, 0x40) * 8
        cpu.reg_write(UC_PPC_REG_3, local.choice([1, 7, 8, 9, 16, 33, 64, local.randrange(1, 65)]))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return list(state["events"]), bytes(cpu.mem_read(BASE, 0x800)), bytes(cpu.mem_read(TABLE, 0x100))

    for index_case, seed in enumerate(cases):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed, "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800AD0EC: 256 cases with sizes 1..64 and scripted callee modes (1, 2, 3..9). func_800ACFA8 is intercepted at its decoded bl site; its size argument and the stack word preset (0x14) are recorded. The linked cell memory and table words are compared.",
        "dependencies": [{"name": "func_800ACFA8", "address": hex(CALLEE), "treatment": "intercepted at decoded bl site 0x800AD114; scripted mode and base"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800ad0ec.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800AD0EC whole-routine comparisons")


if __name__ == "__main__":
    main()
