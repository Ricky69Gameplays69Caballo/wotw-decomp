"""Differentially verify the C45F0 packed-image-state loader."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
    UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13,
    UC_PPC_REG_14, UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_PC,
    UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR,
    UC_PPC_REG_MSR)

NAME, START = "func_800C45F0", 0x800C45F0
RECORDS, IMAGE = 0x80204E1C, 0x816C0000
OBJECTS, OBJECT_STRIDE = 0x816D0000, 0x300
LOG, DISABLE, RESTORE = 0x800C0460, 0x8008B060, 0x8008B088
SOURCE = ROOT / "research/func_800C45F0_candidates.cpp"
LINKER = ROOT / "research/func_800C45F0_candidates.ld"
EXTRAS = [ROOT / f"research/{name}" for name in (
    "func_800C4D5C_candidates.cpp", "func_800CCB84_candidates.cpp",
    "func_800CCC90_candidates.cpp", "func_800CCA64_candidates.cpp",
    "func_800CCE48_candidates.cpp")]
REPORT = ROOT / "build/research/func-800C45F0-verification.json"


def setup(machine, seed, target_handle, format_id, offset, live, image_pointer):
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

    records = bytearray(rng.randbytes(64 * 0x98))
    for index in range(64):
        struct.pack_into(">I", records, index * 0x98 + 0x88, 1)
        struct.pack_into(">I", records, index * 0x98 + 0x94, rng.getrandbits(32))
    struct.pack_into(">I", records, target_handle * 0x98 + 0x88, 0)
    object_pointer = OBJECTS + target_handle * OBJECT_STRIDE if live else 0
    struct.pack_into(">I", records, target_handle * 0x98 + 4, object_pointer)
    c.mem_write(RECORDS, bytes(records))
    c.mem_write(OBJECTS, rng.randbytes(64 * OBJECT_STRIDE))
    image = bytearray(rng.randbytes(0x60))
    struct.pack_into(">H", image, 0x1E, format_id)
    struct.pack_into(">I", image, 0x20, rng.getrandbits(32))
    struct.pack_into(">I", image, 0x24, rng.getrandbits(32))
    struct.pack_into(">I", image, 0x28, rng.getrandbits(32))
    c.mem_write(IMAGE, bytes(image))
    c.reg_write(UC_PPC_REG_3, IMAGE if image_pointer else 0)
    c.reg_write(UC_PPC_REG_4, offset & 0xFFFFFFFF)
    c.reg_write(UC_PPC_REG_5, 0x4C450000 | target_handle)


def run(machine, entry):
    c = machine.cpu
    calls = []
    def hook(uc, address, size, data):
        if address == LOG:
            calls.append(("log", uc.reg_read(UC_PPC_REG_4)))
            uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif address == DISABLE:
            calls.append(("disable",))
            uc.reg_write(UC_PPC_REG_3, 0)
            uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif address == RESTORE:
            calls.append(("restore", uc.reg_read(UC_PPC_REG_3)))
            uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
    hook_id = c.hook_add(UC_HOOK_CODE, hook)
    c.emu_start(entry, STOP, count=250000)
    c.hook_del(hook_id)
    saved = (UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_13,
             *range(UC_PPC_REG_14, UC_PPC_REG_14 + 18))
    handle = c.reg_read(UC_PPC_REG_3)
    object_index = handle if handle < 64 else 0
    return (handle, calls, tuple(c.reg_read(x) for x in saved),
        tuple(c.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18)),
        c.reg_read(UC_PPC_REG_1), c.reg_read(UC_PPC_REG_LR),
        c.reg_read(UC_PPC_REG_CR) & 0x00FFF000,
        bytes(c.mem_read(RECORDS, 64 * 0x98)),
        bytes(c.mem_read(OBJECTS + object_index * OBJECT_STRIDE, OBJECT_STRIDE)),
        bytes(c.mem_read(IMAGE, 0x60)))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    if dol.sha1 != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab":
        raise ValueError("wrong DOL revision")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "func_800C45F0_candidates", EXTRAS)
    old = PowerPCMachine(dol, {NAME: (START, "gpr")})
    new = PowerPCMachine(dol, {NAME: (START, "gpr")}, elf=elf)
    cases = []
    formats = (0, 10, 25, 0xFFFF)
    offsets = (0, 1, 0x7FFF, 0x8000, 0xFFFFFFFF)
    for handle in range(64):
        for fmt_i, format_id in enumerate(formats):
            cases.append((handle, format_id, offsets[(handle + fmt_i) % len(offsets)], 1, 1))
    rng = random.Random(0xC45F0)
    for _ in range(40):
        cases.append((rng.randrange(64), rng.choice(formats), rng.getrandbits(32), 1, 1))
    cases.extend([(0, 10, 0, 0, 1), (12, 25, 0xFFFFFFFF, 1, 0),
                  (63, 0xFFFF, 0x80000000, 0, 0)])
    for i, (handle, format_id, offset, live, image_pointer) in enumerate(cases):
        setup(old, 0x45F00000 + i, handle, format_id, offset, live, image_pointer)
        setup(new, 0x45F00000 + i, handle, format_id, offset, live, image_pointer)
        expected = run(old, START)
        actual = run(new, new.symbols[NAME])
        if expected != actual:
            object_diffs = [(off, expected[8][off:off + 4].hex(), actual[8][off:off + 4].hex())
                            for off in range(0, len(expected[8]), 4) if expected[8][off:off + 4] != actual[8][off:off + 4]]
            raise AssertionError({"case": i, "fixture": (handle, format_id, offset, live, image_pointer),
                "return_calls": (expected[:2], actual[:2]), "abi_equal": expected[2:7] == actual[2:7],
                "records_equal": expected[7] == actual[7], "object_equal": expected[8] == actual[8], "object_diffs": object_diffs[:20],
                "image_equal": expected[9] == actual[9]})
    inputs = [Path(__file__), SOURCE, LINKER, *EXTRAS, elf, elf.with_suffix(".o"), ROOT / "baserom.dol"]
    report = {"status": "passed", "name": NAME, "address": START, "size": 416,
        "dol_sha1": dol.sha1, "cases": len(cases), "calls_compared": {NAME: len(cases)},
        "per_function_addresses": {NAME: START},
        "scope": "Compares the 416-byte packed image-state loader for all 64 selected handle positions, formats 0/10/25/0xFFFF, unsigned offset boundaries and randomized offsets, plus null image and missing renderer-resource exits. The candidate composes C4D5C and CCB84/CCC90/CCA64/CCE48 as compiled C; DOL and candidate runs intercept the same logger and OS interrupt boundaries. Return handle, cleanup/update call order, complete renderer-record memory, renderer-object bytes, source image, saved registers, FPRs, stack and CR are compared.",
        "dependencies": ["func_800C4D5C, func_800CCB84, func_800CCC90, func_800CCA64, func_800CCE48 execute as compiled C in the candidate path", "func_800C0460 and OSDisableInterrupts/OSRestoreInterrupts intercepted at matching boundaries"],
        "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest(),
        "source_sha256": {str(p.relative_to(ROOT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL differential cases")


if __name__ == "__main__": main()
