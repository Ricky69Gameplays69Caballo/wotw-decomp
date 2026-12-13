"""Verify func_8004AFAC's category-gated random timer refresh."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_25,
                               UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC, UC_PPC_REG_FPR0)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACRefreshTimerRollPath"
START, RAND, END_SENTINEL, END_UPDATED = 0x8004B9E8, 0x800827AC, 0x8004BAD0, 0x8004BACC
SELF, OUTPUT = 0x81330000, 0x81E00000
REPORT = ROOT / "build/research/player-combat-refresh-timer-roll-verification.json"
SUPPORTED = (0x16, 0x10, 0x11, 0x3B, 0x32, 0x3A)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fbits(value):
    return struct.pack(">f", value)


def reset(machine, threshold_byte, category, timer_bits, random_value, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    body = bytearray(rng.getrandbits(8) for _ in range(0x400))
    body[0x44:0x48] = struct.pack(">I", timer_bits)
    body[0x2E4] = threshold_byte & 0xFF
    cpu.mem_write(SELF, bytes(body))
    cpu.mem_write(OUTPUT, bytes([0x5A]) * 0x20)
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_25, category)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    timer_value = struct.unpack(">f", struct.pack(">I", timer_bits))[0]
    cpu.reg_write(UC_PPC_REG_FPR0 + 11,
                  int.from_bytes(struct.pack(">d", float(timer_value)), "big"))
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    rng = random.Random(0xB9E8)
    cases = []
    for signed_byte in range(-128, 128):
        threshold = signed_byte + 25
        percentages = (0, max(0, min(99, threshold - 1)),
                       max(0, min(99, threshold)), 99)
        for category in SUPPORTED:
            for choice, percentage in enumerate(percentages):
                quotient = 12345 if (signed_byte + choice) & 1 else 0
                cases.append((signed_byte, category, 0x3E800000,
                              quotient * 100 + percentage, len(cases) + 1))
    for category in (0, 0x21, 0xFF):
        for signed_byte in (-128, -1, 0, 74, 102, 127):
            cases.append((signed_byte, category, 0x3E800000,
                          rng.randrange(0x7FFFFFFF), len(cases) + 1))
    for category in SUPPORTED:
        cases.append((rng.randrange(-128, 128), category, 0xBF800000,
                      rng.randrange(0x7FFFFFFF), len(cases) + 1))

    capture = {"random_calls": 0, "random_value": 0, "route": None}
    def random_stub(cpu, address, size, data):
        capture["random_calls"] += 1
        cpu.reg_write(UC_PPC_REG_0 + 3, capture["random_value"])
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    def stop_at_route(cpu, address, size, data):
        if address in (END_SENTINEL, END_UPDATED):
            capture["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)
    original.cpu.hook_add(UC_HOOK_CODE, random_stub, begin=RAND, end=RAND)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_route,
                          begin=min(END_SENTINEL, END_UPDATED),
                          end=max(END_SENTINEL, END_UPDATED))

    for case_num, (threshold_byte, category, timer_bits, random_value, seed) in enumerate(cases):
        reset(original, threshold_byte, category, timer_bits, random_value, seed)
        capture.update(random_calls=0, random_value=random_value, route=None)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=150)
        route = capture["route"]
        if route is None:
            raise AssertionError({"case": case_num, "stage": "original route",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC)),
                                  "random_calls": capture["random_calls"]})
        expected_timer = bytes(original.cpu.mem_read(SELF + 0x44, 4))
        expected_body = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_calls = capture["random_calls"]

        reset(candidate, threshold_byte, category, timer_bits, random_value, seed)
        actual_route = candidate.call(NAME, SELF, category, random_value, OUTPUT)
        actual_calls, reported_route = struct.unpack(">2I", candidate.cpu.mem_read(OUTPUT, 8))
        actual_timer = bytes(candidate.cpu.mem_read(SELF + 0x44, 4))
        actual_body = bytes(candidate.cpu.mem_read(SELF, 0x400))
        if (route, expected_calls, expected_timer, expected_body) != (
                actual_route, actual_calls, actual_timer, actual_body) or reported_route != actual_route:
            raise AssertionError({"case": case_num,
                                  "input": (threshold_byte, hex(category), hex(timer_bits), random_value),
                                  "expected": (hex(route), expected_calls, expected_timer.hex()),
                                  "actual": (hex(actual_route), actual_calls, actual_timer.hex(), hex(reported_route))})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_refresh_timer_roll.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases)} pristine-DOL cases at 0x{START:08X}; covers all signed selector bytes, six supported and three unsupported categories, controlled rand() values around the percentage threshold, category 0x16's unconditional formula branch, and the -1 timer sentinel. rand() is intercepted at 0x{RAND:08X}."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
