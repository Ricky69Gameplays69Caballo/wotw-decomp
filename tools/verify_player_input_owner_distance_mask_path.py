"""Compare the owner-distance mask split with pristine DOL code."""
import hashlib
import json
import math
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_23,
                               UC_PPC_REG_11, UC_PPC_REG_24, UC_PPC_REG_25, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "FilterInvalidInputsOwnerDistanceMaskPath"
START, END = 0x800388EC, 0x80038958
SELF, OWNER = 0x81330000, 0x81340000
REPORT = ROOT / "build/research/player-input-owner-distance-mask-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, distance_bits, gate, high, low):
    cpu = machine.cpu
    cpu.mem_write(SELF, bytes(0x900))
    cpu.mem_write(OWNER, bytes(0xB400))
    cpu.mem_write(SELF + 0x834, struct.pack(">I", OWNER))
    cpu.mem_write(OWNER + 0x87D4, struct.pack(">I", distance_bits))
    cpu.mem_write(OWNER + 0x87D8, struct.pack(">I", gate))
    cpu.reg_write(UC_PPC_REG_23, high)
    cpu.reg_write(UC_PPC_REG_24, low)
    cpu.reg_write(UC_PPC_REG_25, OWNER)
    cpu.reg_write(UC_PPC_REG_11, OWNER + 0x10000)
    cpu.reg_write(UC_PPC_REG_31, SELF)


def run_original(machine, distance_bits, gate, high, low):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    fixture(machine, distance_bits, gate, high, low)
    cpu.ctl_flush_tb()
    cpu.emu_start(START, STOP, count=200)
    if cpu.reg_read(UC_PPC_REG_PC) != END:
        raise AssertionError(f"original stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_input_candidates")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_segment": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    original.cpu.hook_add(UC_HOOK_CODE, lambda uc, pc, size, user: uc.emu_stop() if pc == END else None)

    threshold_bits = struct.unpack(">I", bytes(original.cpu.mem_read(0x800F3F50, 4)))[0]
    threshold = struct.unpack(">f", struct.pack(">I", threshold_bits))[0]
    values = [-math.inf, -1e20, -1.0, math.nextafter(threshold, -math.inf), threshold,
              math.nextafter(threshold, math.inf), 1.0, 1e20, math.inf, math.nan]
    distance_words = [struct.unpack(">I", struct.pack(">f", x))[0] for x in values]
    fixtures = []
    for bits in distance_words:
        for gate in (0, 1, 0x80000000, 0xFFFFFFFF):
            for low in (0xFFFFFFFF, 0x00018000, 0x00014000, 0x00010000, 0x00008000, 0x00004000):
                fixtures.append((bits, gate, 0xA55A1234, low))
    rng = random.Random(0x388EC)
    for _ in range(1024):
        fixtures.append((rng.getrandbits(32), rng.getrandbits(32),
                         rng.getrandbits(32), rng.getrandbits(32)))

    for index, args in enumerate(fixtures):
        run_original(original, *args)
        fixture(candidate, *args)
        candidate.call(NAME, SELF, 0, args[2], args[3])
        expected = (original.cpu.reg_read(UC_PPC_REG_23), original.cpu.reg_read(UC_PPC_REG_24))
        actual = (candidate.cpu.reg_read(UC_PPC_REG_3), candidate.cpu.reg_read(UC_PPC_REG_4))
        if expected != actual:
            raise AssertionError({"case": index, "args": args,
                                  "expected": tuple(hex(x) for x in expected),
                                  "actual": tuple(hex(x) for x in actual)})

    source = ROOT / "research/player_input_candidates.cpp"
    script = ROOT / "research/player_input_candidates.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_input_candidates.cpp": sha(source),
                          "research/player_input_candidates.ld": sha(script),
                          "tools/verify_player_input_owner_distance_mask_path.py": sha(Path(__file__))},
        "elf_path": "build/research/player_input_candidates.elf", "elf_sha256": sha(elf),
        "per_function": {NAME: len(fixtures)}, "compile_commands": commands,
        "scope": f"{len(fixtures):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; compares both input words for threshold boundaries, infinities, NaN, randomized float bit patterns, and owner gate values."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(fixtures), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
