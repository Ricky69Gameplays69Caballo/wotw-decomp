"""Verify renderer-resource release against the pristine DOL."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools
from unicorn import UC_HOOK_CODE, UcError
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
                               UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13,
                               UC_PPC_REG_14, UC_PPC_REG_FPR14, UC_PPC_REG_LR,
                               UC_PPC_REG_PC, UC_PPC_REG_CR, UC_PPC_REG_CTR,
                               UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR)

NAME = "func_800C4E58"
START = 0x800C4E58
REGISTRY = 0x8020741C
RENDERER_RECORDS = 0x80204E1C
RENDERER_STATE = 0x80208D1C
LOGGER, RELEASE_RENDERER, RESET_VOICE, INIT_RESOURCE = (
    0x800C03A8, 0x800C44A8, 0x800C51CC, 0x800C5480)
SOURCE = ROOT / "research/func_800C4E58_candidates.cpp"
LINKER = ROOT / "research/func_800C4E58_candidates.ld"
VOICE_SOURCE = ROOT / "research/func_800C51CC_candidates.cpp"
RESOURCE_SOURCE = ROOT / "research/func_800C5480_candidates.cpp"
REPORT = ROOT / "build/research/func-800C4E58-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def put_u32(data, offset, value):
    data[offset:offset + 4] = struct.pack(">I", value & 0xFFFFFFFF)


def setup(machine, case_number, index, primary, secondary, busy, primary_state,
          secondary_state, valid_primary):
    cpu = machine.cpu
    rng = random.Random(0x4E580000 + case_number)
    for reg in range(32):
        cpu.reg_write(UC_PPC_REG_0 + reg, rng.getrandbits(32))
    for reg in range(32):
        cpu.reg_write(UC_PPC_REG_FPR14 + reg - 14,
                      struct.unpack(">Q", struct.pack(">d", reg + 0.875))[0])
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_2, 0x802713A0)
    cpu.reg_write(UC_PPC_REG_13, 0x802613A0)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_CR, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_CTR, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_XER, rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_FPSCR, 0)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)

    registry = bytearray(rng.randbytes(64 * 0x64))
    slot_offset = index * 0x64
    put_u32(registry, slot_offset + 0, primary)
    put_u32(registry, slot_offset + 4, secondary)
    put_u32(registry, slot_offset + 0x58, busy)
    put_u32(registry, slot_offset + 0x5C, rng.getrandbits(32))
    cpu.mem_write(REGISTRY, bytes(registry))

    records = bytearray(rng.randbytes(64 * 0x98))
    if valid_primary:
        put_u32(records, primary * 0x98 + 0x94, 0x816B0000 + case_number * 4)
    if secondary >= 0:
        put_u32(records, secondary * 0x98 + 0x94, 0x816B1000 + case_number * 4)
    cpu.mem_write(RENDERER_RECORDS, bytes(records))

    state = bytearray(rng.randbytes(64 * 4))
    put_u32(state, primary * 4, primary_state)
    if secondary >= 0:
        put_u32(state, secondary * 4, secondary_state)
    cpu.mem_write(RENDERER_STATE, bytes(state))
    cpu.reg_write(UC_PPC_REG_3, index)


def run(machine, entry, candidate_addresses=None):
    cpu = machine.cpu
    calls = []
    c51cc_candidate = candidate_addresses.get("func_800C51CC") if candidate_addresses else None
    c5480_candidate = candidate_addresses.get("func_800C5480") if candidate_addresses else None

    def hook(uc, address, size, user_data):
        if address == LOGGER:
            calls.append(("logger", uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4)))
            uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif address == RELEASE_RENDERER:
            calls.append(("release_renderer", uc.reg_read(UC_PPC_REG_3)))
            uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif address in (RESET_VOICE, c51cc_candidate):
            calls.append(("reset_voice", uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4)))
        elif address in (INIT_RESOURCE, c5480_candidate):
            calls.append(("init_resource", uc.reg_read(UC_PPC_REG_3)))

    handle = cpu.hook_add(UC_HOOK_CODE, hook)
    try:
        cpu.emu_start(entry, STOP, count=200000)
    except UcError as error:
        raise AssertionError(f"emulation error at {cpu.reg_read(UC_PPC_REG_PC):#x}: {error}") from error
    cpu.hook_del(handle)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"did not return; PC={cpu.reg_read(UC_PPC_REG_PC):#x}")

    preserved_gprs = [UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_13,
                      *range(UC_PPC_REG_14, UC_PPC_REG_14 + 18)]
    regs = tuple(cpu.reg_read(reg) for reg in preserved_gprs)
    fprs = tuple(cpu.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18))
    memory = (bytes(cpu.mem_read(REGISTRY, 64 * 0x64)),
              bytes(cpu.mem_read(RENDERER_RECORDS, 64 * 0x98)),
              bytes(cpu.mem_read(RENDERER_STATE, 64 * 4)))
    return (cpu.reg_read(UC_PPC_REG_3), calls, regs, fprs,
            cpu.reg_read(UC_PPC_REG_1), cpu.reg_read(UC_PPC_REG_LR),
            cpu.reg_read(UC_PPC_REG_CR) & 0x00FFF000, memory)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if dol.sha1 != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab":
        raise ValueError("Wrong original DOL revision")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "func_800C4E58_candidates",
                                (VOICE_SOURCE, RESOURCE_SOURCE))
    functions = {NAME: (START, "gpr")}
    old = PowerPCMachine(dol, functions)
    new = PowerPCMachine(dol, functions, elf=elf)
    candidate_addresses = {name: new.elf_symbols[name]
                           for name in ("func_800C51CC", "func_800C5480")}

    cases = []
    # Every registry index on the busy early return and missing-record failure.
    for index in range(64):
        cases.append((index, index, -1, 1 + index, 0, 0, False))
        cases.append((index, index, -1, 0, index % 4, 0, False))
    # Exercise primary/secondary cleanup and state-gated renderer release.
    for index in range(64):
        primary = index
        secondary = -1 if index % 2 else (index + 1) % 64
        cases.append((index, primary, secondary, 0, index % 5, (index + 2) % 5, True))
    for primary_state in (0, 1, 2, 3, 0xFFFFFFFF):
        for secondary_state in (0, 1, 2, 3, 0xFFFFFFFF):
            cases.append((3, 9, 10, 0, primary_state, secondary_state, True))
    # Same-handle secondary associations and boundary handle indices.
    cases.extend([
        (0, 0, 0, 0, 2, 3, True),
        (63, 63, 63, 0, 0xFFFFFFFF, 2, True),
        (17, 17, -1, 0, 2, 0, True),
    ])

    for case_number, case in enumerate(cases):
        index, primary, secondary, busy, primary_state, secondary_state, valid = case
        setup(old, case_number, index, primary, secondary, busy,
              primary_state, secondary_state, valid)
        setup(new, case_number, index, primary, secondary, busy,
              primary_state, secondary_state, valid)
        expected = run(old, START)
        actual = run(new, new.symbols[NAME], candidate_addresses)
        if expected != actual:
            raise AssertionError({"case": case_number, "fixture": case,
                                  "return_and_calls": (expected[:2], actual[:2]),
                                  "registers": (expected[2:7], actual[2:7]),
                                  "memory_equal": expected[7] == actual[7]})

    inputs = [Path(__file__), SOURCE, LINKER, VOICE_SOURCE, RESOURCE_SOURCE,
              elf, elf.with_suffix(".o"), ROOT / "baserom.dol"]
    result = {
        "status": "passed", "name": NAME, "address": START, "size": 300,
        "dol_sha1": dol.sha1, "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: START},
        "scope": "Whole release routine compared across busy and missing-record failures, every registry/primary handle index, secondary absent/present/same-handle associations, and every primary/secondary state class around the release gate. Compared logger/release calls and order, composed reset/init helper traces, full registry/renderer-record/state memory, return value, preserved GPR/FPR and CR fields, stack, and return address.",
        "dependencies": ["func_800C51CC and func_800C5480 executed as their independently verified C candidates; func_800C44A8 and func_800C03A8 intercepted at call boundaries"],
        "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": sha(elf),
        "source_sha256": {str(path.relative_to(ROOT)).replace("\\", "/"): sha(path) for path in inputs},
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "function": NAME}, indent=2))


if __name__ == "__main__":
    main()
