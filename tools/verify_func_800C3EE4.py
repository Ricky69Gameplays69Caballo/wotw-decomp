"""Differentially verify renderer-key release and handle cleanup."""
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

NAME, START, KEY = "func_800C3EE4", 0x800C3EE4, 0x4C110002
REGISTRY, RECORDS, TABLE = 0x8020741C, 0x80204E1C, 0x8020921C
STATE, LOOKUP, ENABLE = 0x80208D1C, 0x80208E1C, 0x80259730
LOG, AUDIO_GET, AUDIO_SET, RENDER_OFF = 0x800C03A8, 0x800CEC8C, 0x800CEC64, 0x800CCB28
SOURCE = ROOT / "research/func_800C3EE4_candidates.cpp"
HELPER_SOURCE = ROOT / "research/func_800C454C_candidates.cpp"
LINKER = ROOT / "research/func_800C3EE4_candidates.ld"
REPORT = ROOT / "build/research/func-800C3EE4-verification.json"


def put(buf, offset, value):
    buf[offset:offset + 4] = struct.pack(">I", value & 0xFFFFFFFF)


def setup(machine, seed, enabled, found, slot_state, primary_state, secondary_state, secondary):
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
    c.reg_write((UC_PPC_REG_0 + 28), 0)
    c.mem_write(ENABLE, struct.pack(">I", int(enabled)))
    reg = bytearray(rng.randbytes(64 * 0x64))
    slot = 5
    base = slot * 0x64
    put(reg, base, 7)
    put(reg, base + 4, secondary if secondary else 0xFFFFFFFF)
    put(reg, base + 0x40, slot_state)
    c.mem_write(REGISTRY, bytes(reg))
    table = bytearray(rng.randbytes(0x600))
    put(table, 0, REGISTRY + base if found else 0x81500000)
    put(table, 0x48, 1)
    c.mem_write(TABLE, bytes(table))
    states = bytearray(rng.randbytes(64 * 4))
    put(states, 7 * 4, primary_state)
    if secondary:
        put(states, secondary * 4, secondary_state)
    c.mem_write(STATE, bytes(states))
    keys = bytearray(rng.randbytes(64 * 8))
    for i in range(64):
        put(keys, i * 8, 0xA000 + i)
        put(keys, i * 8 + 4, 0xB000 + i)
    put(keys, 0, slot)
    put(keys, 4, KEY)
    c.mem_write(LOOKUP, bytes(keys))
    records = bytearray(rng.randbytes(64 * 0x98))
    for handle in (7, secondary if secondary else 0):
        if handle:
            put(records, handle * 0x98 + 4, 0x816D0000 + handle * 0x100)
    c.mem_write(RECORDS, bytes(records))
    c.mem_write(0x816D0000, rng.randbytes(0x5000))
    c.reg_write(UC_PPC_REG_3, KEY)


def run(machine, entry):
    c = machine.cpu
    calls = []
    def hook(uc, address, size, data):
        if address == LOG:
            calls.append((address,))
            uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif address in (AUDIO_GET, AUDIO_SET, RENDER_OFF):
            args = (uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4))
            calls.append((address, args[0]) if address == AUDIO_GET else (address, *args))
            uc.reg_write(UC_PPC_REG_3, 0xAC000000 | (args[0] & 0xFFFF) if address == AUDIO_GET else 0)
            uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
    hook_id = c.hook_add(UC_HOOK_CODE, hook)
    c.emu_start(entry, STOP, count=200000)
    c.hook_del(hook_id)
    saved = (UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_13,
             *range(UC_PPC_REG_14, UC_PPC_REG_14 + 18), (UC_PPC_REG_0 + 28))
    return (calls, tuple(c.reg_read(x) for x in saved),
        tuple(c.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18)),
        c.reg_read(UC_PPC_REG_1), c.reg_read(UC_PPC_REG_LR),
        c.reg_read(UC_PPC_REG_CR) & 0x00FFF000,
        bytes(c.mem_read(REGISTRY, 64 * 0x64)), bytes(c.mem_read(TABLE, 0x600)),
        bytes(c.mem_read(STATE, 64 * 4)), bytes(c.mem_read(RECORDS, 64 * 0x98)),
        bytes(c.mem_read(LOOKUP, 64 * 8)), bytes(c.mem_read(0x816D0000, 0x5000)))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if dol.sha1 != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab":
        raise ValueError("wrong DOL revision")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "func_800C3EE4_candidates", [HELPER_SOURCE])
    old = PowerPCMachine(dol, {NAME: (START, "gpr")})
    new = PowerPCMachine(dol, {NAME: (START, "gpr")}, elf=elf)
    cases = [(False, True, 0, 2, 2, 12), (True, False, 0, 2, 2, 12),
        (True, True, 2, 2, 2, 12), (True, True, 0, 3, 2, 12),
        (True, True, 0, 2, 0, 12), (True, True, 0, 2, 2, 0),
        (True, True, 0, 2, 2, -1), (True, False, 0, 0, 0, 12)]
    rng = random.Random(0x3EE4)
    for _ in range(64):
        cases.append((True, bool(rng.randrange(2)), rng.choice((0, 1, 2)),
            rng.choice((0, 2, 3)), rng.choice((0, 2, 3)), rng.choice((-1, 0, 12))))
    for i, case in enumerate(cases):
        for machine in (old, new):
            setup(machine, 0x3EE40000 + i, *case)
        expected = run(old, START)
        actual = run(new, new.symbols[NAME])
        if expected != actual:
            differences = []
            for label, left, right in zip(("registry", "renderer_table", "states", "records", "lookup"), expected[6:11], actual[6:11]):
                offsets = [off for off, (a, b) in enumerate(zip(left, right)) if a != b]
                if offsets: differences.append((label, [(off, left[off:off+4].hex(), right[off:off+4].hex()) for off in offsets[:12]]))
            raise AssertionError({"case": i, "fixture": case, "calls": (expected[0], actual[0]),
                "state_equal": expected[6:11] == actual[6:11], "state_diffs": differences, "tail_equal": expected[11] == actual[11],
                "abi_equal": expected[1:6] == actual[1:6]})
    inputs = [Path(__file__), SOURCE, HELPER_SOURCE, LINKER, elf, elf.with_suffix(".o"), ROOT / "baserom.dol"]
    report = {"status": "passed", "name": NAME, "address": START, "size": 444,
        "dol_sha1": dol.sha1, "cases": len(cases), "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: START},
        "scope": "Compares the renderer-resource key release path across global and key lookup gates, busy registry records, renderer-table identity hit/miss, primary/secondary handle state gates, and randomized state combinations. Compares ordered log/audio/render cleanup calls, complete registry/table/handle-state/record/key memory, ABI state, and return boundary. The C454C helper executes as a compiled candidate in the candidate path; audio/render side effects and logging are intercepted at matching DOL boundaries.",
        "dependencies": ["func_800C4C84 executes from pristine DOL", "func_800C454C candidate composes into the candidate path", "func_800C03A8, func_800CEC8C, func_800CEC64 and func_800CCB28 intercepted at matching boundaries"],
        "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest(),
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL differential cases")


if __name__ == "__main__": main()
