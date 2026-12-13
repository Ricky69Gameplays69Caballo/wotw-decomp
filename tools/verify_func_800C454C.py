"""Compare the renderer-record detach helper against the pristine DOL."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
    UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13, UC_PPC_REG_14,
    UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_PC, UC_PPC_REG_CR,
    UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR)

NAME, START, RECORD = "func_800C454C", 0x800C454C, 0x816A0000
DEPENDENCIES = (0x800CEC8C, 0x800CEC64, 0x800CCB28)
SOURCE = ROOT / "research/func_800C454C_candidates.cpp"
LINKER = ROOT / "research/func_800C454C_candidates.ld"
REPORT = ROOT / "build/research/func-800C454C-verification.json"


def setup(machine, seed, record_pointer, resource_pointer):
    c = machine.cpu
    rng = random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0 + i, rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14 + i, rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1, STACK)
    c.reg_write(UC_PPC_REG_2, 0x802713A0)
    c.reg_write(UC_PPC_REG_13, 0x802613A0)
    c.reg_write(UC_PPC_REG_LR, STOP)
    c.reg_write(UC_PPC_REG_CR, rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_CTR, rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER, rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_FPSCR, 0)
    c.reg_write(UC_PPC_REG_MSR, 0x2000)
    c.mem_write(RECORD, rng.randbytes(0xA0))
    if record_pointer:
        c.mem_write(record_pointer, rng.randbytes(0xA0))
        if resource_pointer:
            c.mem_write(record_pointer + 4, struct.pack(">I", resource_pointer))
    c.reg_write(UC_PPC_REG_3, record_pointer)


def run(machine, entry):
    c = machine.cpu
    calls = []
    def hook(uc, address, size, data):
        if address not in DEPENDENCIES:
            return
        args = (uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4))
        calls.append((address, args))
        if address == DEPENDENCIES[0]:
            uc.reg_write(UC_PPC_REG_3, 0xA71C0000 | (args[0] & 0xFFFF))
        else:
            uc.reg_write(UC_PPC_REG_3, 0x12345678)
        uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
    hook_id = c.hook_add(UC_HOOK_CODE, hook)
    c.emu_start(entry, STOP, count=100000)
    c.hook_del(hook_id)
    preserved = (UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_13,
                 *range(UC_PPC_REG_14, UC_PPC_REG_14 + 18))
    return (calls, tuple(c.reg_read(reg) for reg in preserved),
            tuple(c.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18)),
            c.reg_read(UC_PPC_REG_1), c.reg_read(UC_PPC_REG_LR),
            c.reg_read(UC_PPC_REG_CR) & 0x00FFF000,
            bytes(c.mem_read(RECORD, 0xA0)),
            bytes(c.mem_read(0x816B0000, 0xA0)))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if dol.sha1 != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab":
        raise ValueError("wrong DOL revision")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "func_800C454C_candidates")
    old = PowerPCMachine(dol, {NAME: (START, "gpr")})
    new = PowerPCMachine(dol, {NAME: (START, "gpr")}, elf=elf)
    cases = [(0, 0), (RECORD, 0), (RECORD, 0x816B0000)]
    rng = random.Random(0x454C)
    cases.extend((RECORD, 0x816B0000 + 4 * i) for i in range(32))
    for i, (record_pointer, resource_pointer) in enumerate(cases):
        setup(old, 0x454C0000 + i, record_pointer, resource_pointer)
        setup(new, 0x454C0000 + i, record_pointer, resource_pointer)
        expected = run(old, START)
        actual = run(new, new.symbols[NAME])
        if expected != actual:
            raise AssertionError({"case": i, "input": (record_pointer, resource_pointer),
                "calls": (expected[0], actual[0]), "memory_equal": expected[6:] == actual[6:],
                "registers_equal": expected[1:6] == actual[1:6]})
    inputs = [Path(__file__), SOURCE, LINKER, elf, elf.with_suffix(".o"), ROOT / "baserom.dol"]
    report = {"status": "passed", "name": NAME, "address": START, "size": 88,
        "dol_sha1": dol.sha1, "cases": len(cases), "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: START},
        "scope": "Compares null record/resource early exits and live renderer resources; checks dependency order/arguments, the record's stored resource state, complete tested record bytes, callee-saved GPR/FPR state, stack, LR and nonvolatile CR. The three downstream rendering/audio helpers are intercepted identically at call boundaries.",
        "dependencies": ["func_800CEC8C", "func_800CEC64", "func_800CCB28 intercepted at matching boundaries"],
        "elf_path": str(elf.relative_to(ROOT)),
        "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest(),
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"):
            hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL differential cases")


if __name__ == "__main__": main()
