"""Verify the C3E0 D7F4 call and caller flag updates through C418."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_INVALID
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_28,
    UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACZeroTargetD7F4ReturnPath"
START, ROUTE = 0x8004C3E0, 0x8004C418
SELF, INPUT, OUTPUT = 0x81330000, 0x81E00000, 0x81D00000
RNG_INDEX, RNG_TABLE, RNG_TABLE_SIZE = 0x800FB5C0, 0x80182480, 0x9C0
REPORT = ROOT / "build/research/player-combat-zero-target-d7f4-return-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    fps, r28, r29, values = case
    rng = random.Random(seed)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    for offset, value in zip((0x2E9, 0x2EA, 0x2ED), values):
        instance[offset] = value & 0xFF
    cpu.mem_write(SELF, bytes(instance))
    cpu.mem_write(0x800FC960, struct.pack(">I", fps & 0xFFFFFFFF))
    rand_context = 0x81690080
    cpu.mem_write(0x802594CC, struct.pack(">I", rand_context))
    cpu.mem_write(rand_context + 0x58, struct.pack(">I", 12345))
    cpu.mem_write(INPUT, struct.pack(">III", SELF, r28, r29))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_28, r28)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_0 + 13, 0x802613A0)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def rng_state(machine):
    cpu = machine.cpu
    return bytes(cpu.mem_read(RNG_INDEX, 4)), bytes(cpu.mem_read(RNG_TABLE, RNG_TABLE_SIZE))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_d7f4_return_path")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    reached = {"route": False}
    fault = {}

    def stop_at_join(cpu, address, size, data):
        if address == ROUTE:
            reached["route"] = True
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_join)
    def on_invalid(cpu, access, address, size, value, data):
        fault.update(address=hex(address), pc=hex(cpu.reg_read(UC_PPC_REG_PC)), size=size)
        return False
    original.cpu.hook_add(UC_HOOK_MEM_INVALID, on_invalid)
    rng = random.Random(0xC3E0)
    cases = []
    fps_values = (0, 1, 30, 60, 255, 0xFFFFFFFF)
    byte_values = (-128, -1, 0, 1, 40, 99, 100, 127)
    for fps in fps_values:
        for a in byte_values:
            for b in byte_values:
                for c in byte_values:
                    cases.append((fps, rng.getrandbits(32), rng.getrandbits(32), (a, b, c)))
    for _ in range(512):
        cases.append((rng.choice(fps_values + (rng.getrandbits(32),)),
            rng.getrandbits(32), rng.getrandbits(32),
            tuple(rng.randrange(-128, 128) for _ in range(3))))

    for index, case in enumerate(cases):
        seed = 0xC3E00000 + index
        setup(original, case, seed)
        reached["route"] = False
        original.cpu.ctl_flush_tb()
        try:
            original.cpu.emu_start(START, STOP, count=50000)
        except Exception as error:
            raise AssertionError({"case": index, "input": case, "fault": fault}) from error
        if not reached["route"]:
            raise AssertionError({"case": index, "reason": "DOL did not reach C418",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        expected_rng = rng_state(original)

        setup(candidate, case, seed)
        candidate.cpu.mem_write(OUTPUT, bytes(12))
        for register in range(32):
            candidate.cpu.reg_write(UC_PPC_REG_0 + register, 0)
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 13, 0x802613A0)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 4, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=50000)
        route, actual_r28, actual_r29 = struct.unpack(">III", candidate.cpu.mem_read(OUTPUT, 12))
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_rng = rng_state(candidate)
        if (route != ROUTE or actual_r28 != expected_r28 or actual_r29 != expected_r29 or
                actual_self != expected_self or actual_rng != expected_rng):
            raise AssertionError({"case": index, "input": case,
                "route": hex(route), "expected_r28": hex(expected_r28),
                "actual_r28": hex(actual_r28), "expected_r29": hex(expected_r29),
                "actual_r29": hex(actual_r29),
                "self_diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:16],
                "rng_index_equal": expected_rng[0] == actual_rng[0],
                "rng_table_equal": expected_rng[1] == actual_rng[1]})

    source = ROOT / "research/player_combat_zero_target_d7f4_return_path.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_d7f4_return_path.ld"
    report = {"status": "passed", "name": NAME, "address": START, "cases": len(cases),
        "dol_sha1": dol.sha1, "routes": [hex(ROUTE)],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [{"name": "func_8004D7F4", "address": "0x8004D7F4",
            "treatment": "pristine-DOL dependency; full AI instance and RNG state compared"}],
        "scope": "Executes the D7F4 dependency from C3E0, verifies its AI/RNG effects, verifies caller r29 OR mask 0xE0, preserves r28, and joins at C418.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_d7f4_return_path.cpp": sha(source),
            "research/player_combat_zero_target_d7f4_return_path.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_d7f4_return.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_d7f4_return_path.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL D7F4 return-path comparisons")


if __name__ == "__main__":
    main()
