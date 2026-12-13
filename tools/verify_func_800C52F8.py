"""Verify the renderer resource-class wrapper against the pristine DOL."""
import hashlib
import itertools
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
                               UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13, UC_PPC_REG_14,
                               UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_PC,
                               UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER,
                               UC_PPC_REG_FPSCR)

NAME = "func_800C52F8"
START = 0x800C52F8
CALLEE = 0x800CA508
SOURCE = ROOT / "research/func_800C52F8_candidates.cpp"
LINKER = ROOT / "research/func_800C52F8_candidates.ld"
REPORT = ROOT / "build/research/func-800C52F8-verification.json"
CALLEE_STUB = bytes.fromhex("4e800020")  # The callee's return is outside this wrapper's claim.


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, args, seed):
    cpu = machine.cpu
    rng = random.Random(seed)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, rng.getrandbits(32))
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_FPR14 + i - 14,
                      struct.unpack(">Q", struct.pack(">d", i + 0.375))[0])
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_2, 0x802713A0)
    cpu.reg_write(UC_PPC_REG_13, 0x802613A0)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    for reg in (UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR):
        cpu.reg_write(reg, 0)
    for i, value in enumerate(args):
        cpu.reg_write(UC_PPC_REG_3 + i, value & 0xFFFFFFFF)


def run(machine, entry):
    cpu = machine.cpu
    forwarded = []
    hook = cpu.hook_add(UC_HOOK_CODE,
                        lambda uc, address, size, user: forwarded.append(
                            (uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4)))
                        if address == CALLEE else None)
    cpu.emu_start(entry, STOP, count=100000)
    cpu.hook_del(hook)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"did not return; PC={cpu.reg_read(UC_PPC_REG_PC):#x}")
    preserved = [UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_13, *range(UC_PPC_REG_14, UC_PPC_REG_14 + 18)]
    # GPR and FPR register numbers occupy different Unicorn namespaces.
    gprs = [cpu.reg_read(reg) for reg in preserved[:21]]
    fprs = [cpu.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18)]
    return forwarded, gprs, fprs, cpu.reg_read(UC_PPC_REG_1), cpu.reg_read(UC_PPC_REG_LR)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if dol.sha1 != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab":
        raise ValueError("Wrong original DOL revision")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "func_800C52F8_candidates")
    old = PowerPCMachine(dol, {NAME: (START, None)})
    new = PowerPCMachine(dol, {NAME: (START, None)}, elf=elf)
    for machine in (old, new):
        machine.cpu.mem_write(CALLEE, CALLEE_STUB)

    rng = random.Random(0xC52F8)
    values = [0, 1, -1, 2, -2, 0x80000000, 0x7FFFFFFF,
              *[rng.getrandbits(32) for _ in range(24)]]
    cases = [(node, texture, palette)
             for node, texture, palette in itertools.product(
                 (0x816A0200, 0, 0xFFFFFFFF), values, values)]
    for index, args in enumerate(cases):
        setup(old, args, index)
        setup(new, args, index)
        expected = run(old, START)
        actual = run(new, new.symbols[NAME])
        if expected != actual:
            raise AssertionError({"case": args, "original": expected, "candidate": actual})

    inputs = [Path(__file__), SOURCE, LINKER, elf, elf.with_suffix(".o"), ROOT / "baserom.dol"]
    result = {
        "status": "passed", "name": NAME, "address": START, "size": 92,
        "dol_sha1": dol.sha1, "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: START},
        "scope": "All zero/nonzero flag combinations including signed and arbitrary nonzero words, and null/non-null node pointers. Compared the actual node/type arguments reaching func_800CA508, ABI-preserved GPR/FPR state, stack pointer, and return address. The callee is replaced at its call boundary with a leaf return because its list mutation is outside this wrapper's claim.",
        "dependencies": ["func_800CA508 intercepted at the call boundary; existing independent engine suite covers that callee"],
        "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": sha(elf),
        "source_sha256": {str(path.relative_to(ROOT)).replace("\\", "/"): sha(path) for path in inputs},
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "function": NAME}, indent=2))


if __name__ == "__main__":
    main()
