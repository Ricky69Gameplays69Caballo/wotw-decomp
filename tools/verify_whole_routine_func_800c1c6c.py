"""Differentially verify the whole original routine func_800C1C6C (object teardown) against the pristine DOL.

func_800CCB28 and func_800D00C8 are intercepted at their call boundaries; their arguments are recorded in order.
The flag at 0x8025975C (through r13, base 0x802613A0) gates the two object cleanups. The words at 0x80204970 onward and
the two object blocks are randomized, and the complete state is compared after each run.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C1C6C"
START = 0x800C1C6C
CCB28, D00C8 = 0x800CCB28, 0x800D00C8
CALLS = {0x800C1CAC: CCB28, 0x800C1CD0: CCB28, 0x800C1CB8: D00C8, 0x800C1CDC: D00C8}
R13 = 0x802613A0
FLAG = 0x8025975C
STATE_BASE, STATE_SIZE = 0x80204960, 0x80
WORD_978 = 0x80204978
OBJECT_A_PTR, OBJECT_B_PTR = 0x80204A24, 0x80204A28
OBJECT_BASE, OBJECT_SIZE = 0x81130100, 0x400
REPORT = ROOT / "build/research/whole-routine-func-800c1c6c-verification.json"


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
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == CCB28:
            state["events"].append(("ccb28", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        elif address == D00C8:
            state["events"].append(("d00c8", cpu.reg_read(UC_PPC_REG_3)))
        else:
            return
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0x1C6C)
    cases = []
    for _ in range(96):
        flag = rng.choice([0, 1, 1, rng.getrandbits(32)])
        seed = rng.getrandbits(32)
        cases.append((flag, seed))

    def run(machine, start, flag, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        state["events"] = []
        cpu.mem_write(FLAG, flag.to_bytes(4, "big"))
        cpu.mem_write(STATE_BASE, bytes(local.getrandbits(8) for _ in range(STATE_SIZE)))
        cpu.mem_write(WORD_978, local.getrandbits(32).to_bytes(4, "big"))
        cpu.mem_write(OBJECT_BASE, bytes(local.getrandbits(8) for _ in range(OBJECT_SIZE)))
        # Each object pointer names a valid object block; its +4 word is zero or a valid inner pointer.
        object_a = OBJECT_BASE + local.randrange(0, 4) * 0x40
        object_b = OBJECT_BASE + 0x200 + local.randrange(0, 4) * 0x40
        for pointer_word, obj in ((OBJECT_A_PTR, object_a), (OBJECT_B_PTR, object_b)):
            cpu.mem_write(pointer_word, obj.to_bytes(4, "big"))
            inner = local.choice([0, OBJECT_BASE + 0x300 + local.randrange(0, 4) * 0x10])
            cpu.mem_write(obj + 4, inner.to_bytes(4, "big"))
            cpu.mem_write(obj + 8, local.getrandbits(32).to_bytes(4, "big"))
        cpu.reg_write(UC_PPC_REG_13, R13)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (list(state["events"]),
            bytes(cpu.mem_read(FLAG, 4)),
            bytes(cpu.mem_read(STATE_BASE, STATE_SIZE)),
            bytes(cpu.mem_read(WORD_978, 4)),
            bytes(cpu.mem_read(OBJECT_BASE, OBJECT_SIZE)))

    for index_case, (flag, seed) in enumerate(cases):
        expected = run(original, START, flag, seed)
        actual = run(candidate, candidate.symbols[NAME], flag, seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "flag": hex(flag),
                "expected": expected[0], "actual": actual[0]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C1C6C: 96 cases with the r13 flag zero and nonzero, valid object pointers with inner pointers zero or valid. func_800CCB28 and func_800D00C8 are intercepted with ordered arguments compared. The flag, the 0x80204960 block, the 0x80204978 word and the 0x400-byte object block are compared in full.",
        "dependencies": [
            {"name": "func_800CCB28", "address": hex(CCB28), "treatment": "decoded from DOL bl at 0x800C1CAC and 0x800C1CD0; intercepted; arguments compared"},
            {"name": "func_800D00C8", "address": hex(D00C8), "treatment": "decoded from DOL bl at 0x800C1CB8 and 0x800C1CDC; intercepted; argument compared"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c1c6c.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C1C6C whole-routine comparisons")


if __name__ == "__main__":
    main()
