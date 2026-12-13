"""Differentially verify the C75C random object-state selection path."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_21,
    UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_22, UC_PPC_REG_27, UC_PPC_REG_28, UC_PPC_REG_29,
    UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACC75CRandomState"
START, RAND = 0x8004C75C, 0x800827AC
SELF, PLAYER, ENV = 0x81330000, 0x81430000, 0x81600000
GLOB, MATCH, PROP = 0x81380000, 0x81390000, 0x81B00000
INPUT, OUTPUT = 0x81D00000, 0x81D10000
ENV_SIZE = 0x22AC + 50 * 0x1BB0
REPORT = ROOT / "build/research/player-combat-zero-target-c75c-random-state-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    obj_index, arena, subtype, roll_a, roll_b, thresholds, fps, seed = case
    rng = random.Random(seed)
    self_data = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", self_data, 0x64, PLAYER)
    self_data[0x40] = 0
    self_data[0x2F1] = thresholds[0] & 0xFF
    self_data[0x2E5] = thresholds[1] & 0xFF
    self_data[0x2E6] = thresholds[2] & 0xFF
    struct.pack_into(">I", self_data, 0x14, rng.getrandbits(32))
    cpu.mem_write(SELF, bytes(self_data))
    cpu.mem_write(PLAYER + 0x87AE, b"\x00")
    env = bytearray(ENV_SIZE)
    obj = 0x22AC + obj_index * 0x1BB0
    struct.pack_into(">I", env, obj + 0x1B94, PROP)
    prop = bytearray(0x100)
    prop[0x85] = subtype
    cpu.mem_write(ENV, bytes(env))
    cpu.mem_write(PROP, bytes(prop))
    cpu.mem_write(0x801A5B44, struct.pack(">I", GLOB))
    cpu.mem_write(GLOB + 0x2D87C, struct.pack(">I", ENV))
    cpu.mem_write(GLOB + 0x518, struct.pack(">I", MATCH))
    cpu.mem_write(MATCH + 0x5BD, bytes([arena]))
    cpu.mem_write(0x800FC960, struct.pack(">I", fps & 0xFFFFFFFF))
    cpu.mem_write(INPUT, struct.pack(">II", SELF, obj_index))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_21, 0x81500000)
    cpu.reg_write(UC_PPC_REG_22, 0)
    cpu.reg_write(UC_PPC_REG_27, obj_index)
    cpu.reg_write(UC_PPC_REG_28, 0xCAFEBABE)
    cpu.reg_write(UC_PPC_REG_29, 0x12345678)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    return (roll_a, roll_b)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_c75c_random_state")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    draws = {"values": [], "index": 0}

    def hook_rng(cpu, address, size, data):
        if address == RAND:
            i = draws["index"]
            if i >= len(draws["values"]):
                raise AssertionError("unexpected RNG call")
            cpu.reg_write(UC_PPC_REG_0 + 3, draws["values"][i])
            draws["index"] += 1
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def stop_at_join(cpu, address, size, data):
        if address == 0x8004C858:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook_rng)
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)

    cases = []
    rng = random.Random(0xC75C)
    arena_subtypes = [(3, 0), (3, 1), (9, 3), (7, 6), (12, 2), (0, 0)]
    thresholds = [(-128, -128, -128), (0, 0, 0), (100, 50, 80),
                  (127, 127, 127), (-1, 99, 1)]
    for index, (arena, subtype) in enumerate(arena_subtypes):
        for rolls in ((0, 0), (99, 99), (100, 32767), (32767, 100),
                      (rng.randrange(32768), rng.randrange(32768))):
            for limits in thresholds:
                cases.append((index % 50, arena, subtype, *rolls, limits,
                              (30, 60, 255)[len(cases) % 3], rng.getrandbits(32)))
    for _ in range(400):
        arena, subtype = rng.choice(arena_subtypes)
        cases.append((rng.randrange(50), arena, subtype,
            rng.randrange(32768), rng.randrange(32768),
            tuple(rng.randrange(-128, 128) for _ in range(3)),
            rng.choice((0, 1, 30, 60, 255)), rng.getrandbits(32)))

    for index, case in enumerate(cases):
        draws["values"] = list(case[3:5]); draws["index"] = 0
        setup(original, case)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP or draws["index"] != 2:
            raise AssertionError({"case": index, "reason": "DOL did not reach C858 after two RNG draws",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC)), "draws": draws})
        expected = bytes(original.cpu.mem_read(SELF, 0x400))
        draws["index"] = 0
        setup(candidate, case)
        candidate.cpu.mem_write(OUTPUT, bytes(12))
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_4, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        actual = bytes(candidate.cpu.mem_read(SELF, 0x400))
        if actual != expected or draws["index"] != 2:
            raise AssertionError({"case": index, "input": case,
                "diffs": [i for i, (a, b) in enumerate(zip(expected, actual)) if a != b][:12],
                "timer_expected": expected[0x14:0x18].hex(),
                "timer_actual": actual[0x14:0x18].hex(),
                "rng_draws": draws["index"]})

    source = ROOT / "research/player_combat_zero_target_c75c_random_state.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_c75c_random_state.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1,
        "routes": ["0x8004c858"], "calls_compared": {NAME: len(cases)},
        "scope": "Compares full 0x400-byte instance across C75C two-roll selection, original IsObjectABomb, signed-byte threshold routing and FPS timer store; RNG draws are deterministic call-boundary inputs.",
        "dependencies": [{"name": "rand", "address": "0x800827AC", "treatment": "deterministic values intercepted identically at the call boundary"},
            {"name": "IsObjectABomb__12CEnvironmentP6OBJECT", "address": "0x80031F18", "treatment": "executed directly from pristine DOL"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_c75c_random_state.cpp": sha(source),
            "research/player_combat_zero_target_c75c_random_state.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_c75c_random_state.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_c75c_random_state.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL C75C random-state comparisons")


if __name__ == "__main__":
    main()
