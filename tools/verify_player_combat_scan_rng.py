"""Compare func_8004AFAC's scan timer and random selection setup with DOL."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

NAME = "Func8004AFACScanTimerAndRandomPath"
RANDOM = 0x8002F338
START, END = 0x8004B238, 0x8004B2A8
SELF, GAME, ENVIRONMENT = 0x81330000, 0x81000000, 0x81900000
GAME_GLOBAL, FPS_GLOBAL = 0x801A5B44, 0x800FC960
REPORT = ROOT / "build/research/player-combat-scan-rng-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def install_hook(machine, calls, result_state):
    def hook(cpu, address, size, user):
        calls.append(cpu.reg_read(UC_PPC_REG_3))
        cpu.reg_write(UC_PPC_REG_3, result_state["value"])
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    machine.cpu.hook_add(UC_HOOK_CODE, hook, begin=RANDOM, end=RANDOM)


def fixture(machine, args):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    (timer_bits, fps, random_result, seed) = args
    rng = random.Random(seed)
    cpu.mem_write(SELF, bytes(rng.getrandbits(8) for _ in range(0x400)))
    cpu.mem_write(GAME, bytes(0x2E000))
    cpu.mem_write(ENVIRONMENT, bytes(0x1000))
    cpu.mem_write(SELF + 0x2F8, struct.pack(">I", timer_bits))
    cpu.mem_write(GAME + 0x2D87C, struct.pack(">I", ENVIRONMENT))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(FPS_GLOBAL, struct.pack(">I", fps))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_31, SELF)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    original_calls, candidate_calls = [], []
    original_result, candidate_result = {"value": 0}, {"value": 0}
    install_hook(original, original_calls, original_result)
    install_hook(candidate, candidate_calls, candidate_result)
    rng = random.Random(0x4B238)
    timer_edges = (0x00000000, 0x80000000, 0x3F800000, 0x3DCCCCCD,
                   0xBF800000, 0x7F800000, 0xFF800000, 0x7FC00001,
                   0x7F7FFFFF, 0x00000001)
    fps_edges = (1, 24, 30, 31, 60, 120, 0xFFFFFFFF)
    cases = []
    for index in range(512):
        timer_bits = timer_edges[index % len(timer_edges)] if index < 128 else rng.getrandbits(32)
        fps = fps_edges[index % len(fps_edges)] if index < 128 else rng.choice(fps_edges)
        random_result = rng.choice((0, 1, 0xFF, 0x100, 0x12345678, 0xFFFFFFFF))
        cases.append((timer_bits, fps, random_result, 0x4B238 + index))

    for index, args in enumerate(cases):
        original_calls.clear()
        candidate_calls.clear()
        fixture(original, args)
        fixture(candidate, args)
        original_result["value"] = candidate_result["value"] = args[2]
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=1000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_game = bytes(original.cpu.mem_read(GAME, 0x2E000))
        expected_environment = bytes(original.cpu.mem_read(ENVIRONMENT, 0x1000))

        candidate.call(NAME, SELF)
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_game = bytes(candidate.cpu.mem_read(GAME, 0x2E000))
        actual_environment = bytes(candidate.cpu.mem_read(ENVIRONMENT, 0x1000))
        if ((expected_self, expected_game, expected_environment, original_calls) !=
                (actual_self, actual_game, actual_environment, candidate_calls)):
            raise AssertionError({"case": index, "args": args,
                                  "timer_bits": {"expected": hex(struct.unpack(">I", expected_self[0x2F8:0x2FC])[0]),
                                                  "actual": hex(struct.unpack(">I", actual_self[0x2F8:0x2FC])[0])},
                                  "random_byte": {"expected": expected_self[0x2C0], "actual": actual_self[0x2C0]},
                                  "calls": (original_calls, candidate_calls),
                                  "game_equal": expected_game == actual_game,
                                  "environment_equal": expected_environment == actual_environment})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_scan_rng.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "dependency_doubles": {"func_8002F338": {"address": f"0x{RANDOM:08X}",
                                                   "behavior": "records environment argument and returns case-controlled 32-bit value"}},
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; compares the full instance, game region, environment region, ordered random-helper argument and returned low-byte accumulation. Covers FPS edges, finite/non-finite timer bit patterns, and randomized random-helper returns. The random helper internals are outside this path claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
