"""Differentially verify the func_8004AFAC CE3C target-index timer through the CEBC join."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_22, UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)
from unicorn import UC_HOOK_CODE

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACCE3CIndexTimer"
START, JOIN = 0x8004CE3C, 0x8004CEBC
SELF = 0x81330000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
FPS = 0x800FC960
REPORT = ROOT / "build/research/player-combat-zero-target-ce3c-index-timer-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    index_bits, byte_2e7, fps, r22, r28, r29, seed = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">H", self_data, 0x48, index_bits & 0xFFFF)
    self_data[0x2E7] = byte_2e7 & 0xFF
    cpu.mem_write(SELF, bytes(self_data))
    cpu.mem_write(FPS, struct.pack(">I", fps))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_22, r22)
    cpu.reg_write(UC_PPC_REG_28, r28)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_ce3c_index_timer")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)

    def stop_at_join(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    rng = random.Random(0xCE3C)
    indices = [0xFFFF, 0x0000, 0x0001, 0x0002, 0xFFFE, 0x7FFF, 0x8000, 0x00FF, 0x0100]
    bytes_2e7 = [0x00, 0x01, 0x7F, 0x80, 0xFF, 0x64, 0x65, 0x9B, 0xC8]
    fps_values = [0, 1, 30, 60, 255, 0xFFFF, 0x10000, 0xFFFFFFFF]
    cases = []
    for index_bits in indices:
        for byte_2e7 in bytes_2e7:
            for fps in fps_values:
                cases.append((index_bits, byte_2e7, fps, rng.getrandbits(32),
                              rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))
    for _ in range(4000):
        cases.append((rng.choice(indices + [rng.getrandbits(16)]),
                      rng.choice(bytes_2e7 + [rng.getrandbits(8)]),
                      rng.choice(fps_values + [rng.getrandbits(32)]),
                      rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32),
                      rng.getrandbits(32)))

    for index, case in enumerate(cases):
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach CEBC join",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)

        setup(candidate, case)
        candidate.cpu.mem_write(INPUT, struct.pack(">IIII", SELF, case[3], case[4], case[5]))
        candidate.cpu.mem_write(OUTPUT, bytes(8))
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_4, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        out_r28, out_r29 = struct.unpack(">II", bytes(candidate.cpu.mem_read(OUTPUT, 8)))
        if actual_self != expected_self or out_r28 != expected_r28 or out_r29 != expected_r29:
            raise AssertionError({"case": index, "input": case,
                "diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:12],
                "r28": [hex(expected_r28), hex(out_r28)], "r29": [hex(expected_r29), hex(out_r29)]})

    source = ROOT / "research/player_combat_zero_target_ce3c_index_timer.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_ce3c_index_timer.ld"
    report = {"status": "passed", "name": NAME, "address": START, "join": JOIN,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "routes": ["0x8004ceb8", "0x8004cebc"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares the full 0x400-byte instance and returned r28/r29 across the r22 bit-0 gate, the signed halfword index at self+0x48 (-1 re-arm from the signed byte at 0x2E7 and the low halfword of u8FramesPerSecond with mulhwu divide-by-25, positive decrement, nonpositive r29 bit 0x40000000), and the r22-clear -1 store, through the CEBC join. No calls are made on this path.",
        "dependencies": [],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_ce3c_index_timer.cpp": sha(source),
            "research/player_combat_zero_target_ce3c_index_timer.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_ce3c_index_timer.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_ce3c_index_timer.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL CE3C index-timer comparisons")


if __name__ == "__main__":
    main()
