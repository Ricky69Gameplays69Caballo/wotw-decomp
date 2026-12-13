"""Differentially verify the renderer-resource slot allocator."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
                               UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13,
                               UC_PPC_REG_14, UC_PPC_REG_FPR14, UC_PPC_REG_LR,
                               UC_PPC_REG_PC, UC_PPC_REG_CR, UC_PPC_REG_CTR,
                               UC_PPC_REG_XER, UC_PPC_REG_FPSCR)

NAME = "func_800C4FBC"
START = 0x800C4FBC
REGISTRY = 0x8020741C
RENDERER_TABLE = 0x8020921C
E58, CF0, C6C00 = 0x800C4E58, 0x800C4CF0, 0x800C6C00
SOURCE = ROOT / "research/func_800C4FBC_candidates.cpp"
LINKER = ROOT / "research/func_800C4FBC_candidates.ld"
REPORT = ROOT / "build/research/func-800C4FBC-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def put_u32(machine, address, value):
    machine.cpu.mem_write(address, struct.pack(">I", value & 0xFFFFFFFF))


def setup(machine, seed, contenders, out_pointer, table_offset):
    cpu = machine.cpu
    rng = random.Random(seed)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, rng.getrandbits(32))
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_FPR14 + i - 14,
                      struct.unpack(">Q", struct.pack(">d", i + 0.625))[0])
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_2, 0x802713A0)
    cpu.reg_write(UC_PPC_REG_13, 0x802613A0)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_CR, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_CTR, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_XER, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_FPSCR, 0)

    registry_bytes = bytearray(rng.randbytes(64 * 0x64))
    for index in range(64):
        base = index * 0x64
        # Randomize all bytes, then make each selection field explicitly
        # ineligible unless the case overrides it.
        registry_bytes[base + 0x3C:base + 0x40] = struct.pack(">I", rng.getrandbits(32))
        registry_bytes[base + 0x54:base + 0x58] = struct.pack(">I", 1)
        registry_bytes[base + 0x5C:base + 0x60] = struct.pack(">I", 0)
        registry_bytes[base + 0x60:base + 0x64] = struct.pack(">I", 1)
    for index, priority in contenders:
        base = index * 0x64
        registry_bytes[base + 0x3C:base + 0x40] = struct.pack(">I", priority)
        registry_bytes[base + 0x54:base + 0x58] = struct.pack(">I", 0)
        registry_bytes[base + 0x5C:base + 0x60] = struct.pack(">I", 1)
        registry_bytes[base + 0x60:base + 0x64] = struct.pack(">I", 0)
    cpu.mem_write(REGISTRY, bytes(registry_bytes))

    table_bytes = bytearray(0x600)
    if contenders:
        selected = -1
        best = 1
        for index, priority in contenders:
            if priority > best:
                selected, best = index, priority
        slot_address = REGISTRY + selected * 0x64
        table_bytes[table_offset:table_offset + 4] = struct.pack(">I", slot_address)
        table_bytes[table_offset + 4:table_offset + 8] = struct.pack(">I", 0x12345678)
    cpu.mem_write(RENDERER_TABLE, bytes(table_bytes))
    cpu.mem_write(0x816A0000, rng.randbytes(0x20))
    args = out_pointer if out_pointer == 0 else 0x816A0000
    cpu.reg_write(UC_PPC_REG_3, args)
    return bytes(registry_bytes), bytes(table_bytes), args


def run(machine, entry, args):
    cpu = machine.cpu
    calls = []

    def dependency_hook(uc, address, size, user_data):
        if address not in (E58, CF0, C6C00):
            return
        # Each dependency consumes only its first register argument.
        call_args = (uc.reg_read(UC_PPC_REG_3),)
        calls.append((address, call_args))
        if address == E58:
            uc.reg_write(UC_PPC_REG_3, 0xA5000000 | call_args[0])
        elif address == CF0:
            uc.reg_write(UC_PPC_REG_3, 0x1234)
        uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))

    hook = cpu.hook_add(UC_HOOK_CODE, dependency_hook)
    cpu.emu_start(entry, STOP, count=500000)
    cpu.hook_del(hook)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"did not return; PC={cpu.reg_read(UC_PPC_REG_PC):#x}")
    preserved_gprs = [UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_13,
                      *range(UC_PPC_REG_14, UC_PPC_REG_14 + 18)]
    gprs = tuple(cpu.reg_read(reg) for reg in preserved_gprs)
    fprs = tuple(cpu.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18))
    memory = (bytes(cpu.mem_read(REGISTRY, 64 * 0x64)),
              bytes(cpu.mem_read(RENDERER_TABLE, 0x600)),
              bytes(cpu.mem_read(0x816A0000, 0x20)))
    return (cpu.reg_read(UC_PPC_REG_3), calls, gprs, fprs,
            cpu.reg_read(UC_PPC_REG_1), cpu.reg_read(UC_PPC_REG_LR),
            cpu.reg_read(UC_PPC_REG_CR) & 0x00FFF000, memory)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if dol.sha1 != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab":
        raise ValueError("Wrong original DOL revision")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "func_800C4FBC_candidates")
    functions = {NAME: (START, "gpr")}
    old = PowerPCMachine(dol, functions)
    new = PowerPCMachine(dol, functions, elf=elf)

    rng = random.Random(0xC4FBC)
    cases = [((), 0, 0)]
    for index in range(64):
        cases.append(([(index, 2 + index)], index & 1, (index % 4) * 0xF0))
    for _ in range(64):
        a, b = rng.sample(range(64), 2)
        priorities = [rng.choice((0, 1, 2, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF)),
                      rng.choice((0, 1, 2, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF))]
        cases.append(([(a, priorities[0]), (b, priorities[1])], rng.randrange(2),
                      rng.choice((0, 0xF0, 0x1E0, 0x300))))
    cases.extend([
        ([(3, 0xFFFFFFFF), (5, 0xFFFFFFFF)], 1, 0xF0),
        ([(7, 1), (8, 0)], 0, 0),
        ([(9, 0x80000000)], 1, 0x1E0),
        ([(63, 0xFFFFFFFF)], 0, 0x300),
    ])

    for case_number, (contenders, use_out, table_offset) in enumerate(cases):
        args = None
        initial = None
        for machine in (old, new):
            registry, table, args = setup(machine, case_number, contenders,
                                          0x816A0000 if use_out else 0,
                                          table_offset)
            initial = registry, table, args
        expected = run(old, START, args)
        actual = run(new, new.symbols[NAME], args)
        if expected != actual:
            raise AssertionError({"case": case_number, "contenders": contenders,
                                 "out_pointer": bool(use_out), "table_offset": table_offset,
                                 "return_and_calls": (expected[:2], actual[:2]),
                                 "registers": (expected[2:7], actual[2:7]),
                                 "memory_equal": expected[7] == actual[7]})

    inputs = [Path(__file__), SOURCE, LINKER, elf, elf.with_suffix(".o"), ROOT / "baserom.dol"]
    result = {
        "status": "passed", "name": NAME, "address": START, "size": 332,
        "dol_sha1": dol.sha1, "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: START},
        "scope": "Whole allocator compared across empty registries; every slot index; randomized pairs, unsigned priority extremes, ties, disqualified slots, and null/non-null output pointers. Compared selected index, released-handle output, exact dependency call order/arguments, registry and renderer-table bytes, preserved GPR/FPR state, nonvolatile CR fields, stack, and return address.",
        "dependencies": ["func_800C4E58", "func_800C4CF0", "func_800C6C00 intercepted at this allocator's call boundaries; all three dependencies have separate pristine-DOL C verification reports"],
        "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": sha(elf),
        "source_sha256": {str(path.relative_to(ROOT)).replace("\\", "/"): sha(path) for path in inputs},
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "function": NAME}, indent=2))


if __name__ == "__main__":
    main()
