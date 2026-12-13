"""Verify the zero-target property random-delay and counter gate."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_31,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACZeroTargetPropertyRollPath"
START = 0x8004C378
ROUTES = (0x8004C3E0, 0x8004C418)
SELF, OBJECT = 0x81330000, 0x81430000
INPUT, OUTPUT = 0x81E00000, 0x81D00000
FRAME, CANDIDATE_FRAME = STACK - 0x90, 0x81D10000
RNG_INDEX, RNG_TABLE = 0x800FB5C0, 0x80182480
RNG_TABLE_SIZE = 0x9C0
RANDOM_DELAY = 0x800FC962
REPORT = ROOT / "build/research/player-combat-zero-target-property-roll-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case, seed, candidate=False):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    flag_set, threshold, initial_counter, delay = case
    rng = random.Random(seed)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", instance, 0x64, OBJECT)
    instance[0x2F2] = threshold & 0xFF
    struct.pack_into(">h", instance, 0x5C, initial_counter)
    cpu.mem_write(SELF, bytes(instance))
    property_object = bytearray(rng.getrandbits(8) for _ in range(0x8800))
    struct.pack_into(">H", property_object, 0x873C, 0x400 if flag_set else 0)
    cpu.mem_write(OBJECT, bytes(property_object))
    # The halfword used for the selected random delay shares the FPS word's low half.
    cpu.mem_write(RANDOM_DELAY, struct.pack(">H", delay & 0xFFFF))
    frame_address = CANDIDATE_FRAME if candidate else FRAME
    frame = bytearray(rng.getrandbits(8) for _ in range(0x120))
    struct.pack_into(">I", frame, 0x84, 0xDEADBEEF)
    cpu.mem_write(frame_address, bytes(frame))
    cpu.mem_write(INPUT, struct.pack(">III", SELF, OBJECT, frame_address))
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def rng_state(machine):
    cpu = machine.cpu
    return (bytes(cpu.mem_read(RNG_INDEX, 4)), bytes(cpu.mem_read(RNG_TABLE, RNG_TABLE_SIZE)))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_property_roll_path")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    captured = {"route": None}

    def stop_at_route(cpu, address, size, data):
        if address in ROUTES:
            captured["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_route)
    rng = random.Random(0xC378)
    cases = []
    for flag_set in (False, True):
        for threshold in (-128, -101, -1, 0, 1, 99, 100, 127):
            for counter in (-32768, -1, 0, 1, 2, 32767):
                for delay in (0, 1, 2, 100, 32767, 32768, 65535):
                    cases.append((flag_set, threshold, counter, delay))
    for _ in range(2048):
        cases.append((bool(rng.randrange(2)), rng.randrange(-128, 128),
                      rng.randrange(-32768, 32768), rng.choice((0, 1, 2, 100, 32767, 32768, 65535))))

    for index, case in enumerate(cases):
        seed = 0xC3780000 + index
        setup(original, case, seed)
        captured["route"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=50000)
        if captured["route"] is None:
            raise AssertionError({"case": index, "reason": "DOL reached no expected route",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_stack = bytes(original.cpu.mem_read(FRAME + 0x84, 4))
        expected_rng = rng_state(original)

        setup(candidate, case, seed, candidate=True)
        candidate.cpu.mem_write(OUTPUT, bytes(4))
        candidate.call(NAME, INPUT, OUTPUT, instruction_budget=50000)
        route = struct.unpack(">I", candidate.cpu.mem_read(OUTPUT, 4))[0]
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_stack = bytes(candidate.cpu.mem_read(CANDIDATE_FRAME + 0x84, 4))
        actual_rng = rng_state(candidate)
        if (route != captured["route"] or actual_self != expected_self or
                actual_stack != expected_stack or actual_rng != expected_rng):
            raise AssertionError({"case": index, "input": case,
                "expected_route": hex(captured["route"]), "actual_route": hex(route),
                "expected_counter": expected_self[0x5C:0x5E].hex(),
                "actual_counter": actual_self[0x5C:0x5E].hex(),
                "expected_stack": expected_stack.hex(), "actual_stack": actual_stack.hex(),
                "rng_index_equal": expected_rng[0] == actual_rng[0],
                "rng_table_diffs": [i for i, (a, b) in enumerate(zip(expected_rng[1], actual_rng[1])) if a != b][:12]})

    source = ROOT / "research/player_combat_zero_target_property_roll_path.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_property_roll_path.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1, "routes": [hex(x) for x in ROUTES],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [{"name": "DUN_RandomNumber__Fii", "address": "0x80004C18",
            "treatment": "pristine-DOL dependency; full random table/index state compared"}],
        "scope": "Covers the property flag 0x400 branch, bounded 0-100 roll against the signed instance byte, random-delay halfword store, positive counter decrement, and C3E0/C418 route. Compares full player instance, stack marker at SP+0x84, exact route, and full global PRNG index/table state. The D7F4 call at C3E0 is outside this path claim.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_property_roll_path.cpp": sha(source),
            "research/player_combat_zero_target_property_roll_path.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_property_roll.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_property_roll_path.elf", "elf_sha256": sha(elf),
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL zero-target property-roll comparisons")


if __name__ == "__main__":
    main()
