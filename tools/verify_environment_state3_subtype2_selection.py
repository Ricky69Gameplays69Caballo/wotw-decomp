"""Differentially verify state-3/subtype-2 nearest-player scan selection."""
import hashlib
import json
import math
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func80031FBCState3Subtype2SelectPlayerPath"
START = 0x80031FBC
JOIN = 0x80032498
MAGNITUDE = 0x800037C0
ENV = 0x81300000
ENV_SIZE = 0x60000
TABLE = 0x22AC
STRIDE = 0x1BB0
GAME = 0x81410000
GAME_GLOBAL = 0x801A5B44
SUBOBJECT = 0x81450000
REPORT = ROOT / "build/research/environment-state3-subtype2-selection-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def f32(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


def next_float(value, toward_positive):
    bits = struct.unpack(">I", struct.pack(">f", value))[0]
    if value >= 0:
        bits += 1 if toward_positive else -1
    else:
        bits += -1 if toward_positive else 1
    return struct.unpack(">f", struct.pack(">I", bits & 0xFFFFFFFF))[0]


def set_regs(cpu, case):
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0x31000000 | (i << 12) | case) & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def prepare(machine, case, object_slot, owner_stat, players, positions, validity, chars):
    cpu = machine.cpu
    set_regs(cpu, case)
    body = bytearray([0x47]) * ENV_SIZE
    off = TABLE + object_slot * STRIDE
    body[off + 0x1BA4] = 3
    body[off + 0x1BA7] = 2
    body[off + 0x1B94:off + 0x1B98] = struct.pack(">I", SUBOBJECT)
    body[off + 0x1B6C:off + 0x1B78] = struct.pack(">fff", 0.0, 0.0, 0.0)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(GAME + 0x2D874, bytes([players]))
    cpu.mem_write(SUBOBJECT + 0x7B, bytes([owner_stat]))
    cpu.mem_write(SUBOBJECT + 0x7C, bytes([(case * 17) & 0xFF]))
    for index in range(players):
        record = GAME + 0x520 + index * 0xB400
        first, second = validity[index]
        cpu.mem_write(record + 0xB388, struct.pack(">I", 0x81470000 + index if first else 0))
        cpu.mem_write(record + 0xB38C, struct.pack(">I", 0x81471000 + index if second else 0))
        cpu.mem_write(record + 0xB8A3, bytes([chars[index]]))
        cpu.mem_write(record + 0xB820, struct.pack(">fff", *positions[index]))
    cpu.reg_write(UC_PPC_REG_3, ENV)
    cpu.reg_write(UC_PPC_REG_4, object_slot)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n')
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "environment_process_paths")
    original = PowerPCMachine(dol, {"original": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    original_join, original_mag, candidate_mag = {"selected": None}, [], []

    def original_hook(cpu, address, size, user_data):
        if address == MAGNITUDE:
            original_mag.append(address)
        if address == JOIN:
            original_join["selected"] = cpu.reg_read(UC_PPC_REG_0 + 27)
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, original_hook, begin=MAGNITUDE, end=JOIN)
    candidate.cpu.hook_add(UC_HOOK_CODE,
                           lambda cpu, address, size, user_data: candidate_mag.append(address),
                           begin=MAGNITUDE, end=MAGNITUDE)

    # Fixtures mix no candidate, skipped rows, all-near, all-far, and boundary distances.
    cases = []
    for slot in range(50):
        for stat in (0, 5, 6, 7, 10, 255):
            mode = (slot + stat) % 5
            count = 1 + ((slot + stat) % 4)
            cases.append((slot, stat, count, mode))
    rng = random.Random(0x323C0)
    for _ in range(512):
        cases.append((rng.randrange(50), rng.choice((0, 1, 4, 5, 6, 7, 10, 20, 255)),
                      rng.randrange(1, 5), rng.randrange(5)))

    table = [struct.unpack(">f", dol.read(0x8017D478 + i * 0xD8, 4))[0] for i in range(11)]
    for case_index, (slot, owner_stat, count, mode) in enumerate(cases):
        validity, chars, positions = [], [], []
        unsigned_adjust = (owner_stat - 5) & 0xFFFFFFFF
        adjustment = 11.0 if unsigned_adjust <= 1 else f32(float(unsigned_adjust))
        for i in range(count):
            char = (i + case_index) % len(table)
            chars.append(char)
            if mode == 0:  # Every eligible entry lies inside its range.
                distance = 1.0 + i
            elif mode == 1:  # Every eligible entry lies outside its range.
                distance = 1000.0 + i
            elif mode == 2:  # Alternating matches and misses exercise last-winner behavior.
                distance = 1.0 if i % 2 == 0 else 1000.0
            elif mode == 3:  # Exact threshold and its adjacent single-precision values.
                limit = f32(table[char] + adjustment)
                distance = (limit, next_float(limit, False), next_float(limit, True))[i % 3]
            else:
                distance = f32(rng.uniform(0.0, 40.0))
            y = 0.0 if mode == 3 else f32(rng.uniform(-1.0, 1.0))
            positions.append((distance, y, 0.0))
            validity.append(((i + case_index) % 7 != 0, (i + case_index) % 5 != 0))

        prepare(original, case_index, slot, owner_stat, count, positions, validity, chars)
        original_join["selected"] = None
        original_mag.clear()
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP or original_join["selected"] is None:
            raise AssertionError(f"original did not reach scan join in case {case_index}")

        prepare(candidate, case_index, slot, owner_stat, count, positions, validity, chars)
        candidate_mag.clear()
        candidate.cpu.ctl_flush_tb()
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        if candidate.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError(f"candidate timed out in case {case_index}")
        selected = candidate.cpu.reg_read(UC_PPC_REG_3)
        expected_magnitudes = len(original_mag)
        if selected != original_join["selected"] or len(candidate_mag) != expected_magnitudes:
            raise AssertionError((case_index, hex(original_join["selected"]), hex(selected),
                                  expected_magnitudes, len(candidate_mag), mode, owner_stat))

    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "scope": "Differential selection prefix from func_80031FBC through original join 0x80032498 for state-3/subtype-2. Exercises 1-4 records, pointer-pair filtering, unsigned owner-stat adjustment, character radius table, single-precision threshold neighbors, multiple simultaneous matches and first-match selection. Compares selected player-record pointer and magnitude-helper call count. The original winner is read from r27 at the join. Downstream pickup/mine callbacks are excluded.",
        "dependencies": [{"name": "MATHS_VectorMagnitude__FP5Vec3F", "address": f"0x{MAGNITUDE:08X}", "treatment": "pristine-DOL helper call; separately reconstructed and verified"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/environment_process_paths.cpp": sha(ROOT / "research/environment_process_paths.cpp"),
                          "research/environment_process_paths.ld": sha(ROOT / "research/environment_process_paths.ld"),
                          str(Path(__file__).relative_to(ROOT)): sha(Path(__file__))},
        "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": sha(elf),
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
