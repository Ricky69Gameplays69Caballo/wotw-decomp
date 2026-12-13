"""Verify the C858 state-2 D7F4 follow-up and caller flag gate."""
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

NAME = "Func8004AFACC858D7F4Gate"
START, JOIN = 0x8004C858, 0x8004C898
SELF, PLAYER, INPUT, OUTPUT = 0x81330000, 0x81430000, 0x81E00000, 0x81D00000
RNG_INDEX, RNG_TABLE, RNG_TABLE_SIZE = 0x800FB5C0, 0x80182480, 0x9C0
REPORT = ROOT / "build/research/player-combat-zero-target-c858-d7f4-gate-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    state, player_state, fps, r28, r29, flags = case
    rng = random.Random(seed)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    instance[0x40] = state
    struct.pack_into(">I", instance, 0x64, PLAYER)
    cpu.mem_write(SELF, bytes(instance))
    player = bytearray(rng.getrandbits(8) for _ in range(0x8800))
    player[0x87AE] = player_state
    cpu.mem_write(PLAYER, bytes(player))
    cpu.mem_write(0x800FC960, struct.pack(">I", fps & 0xFFFFFFFF))
    rand_context = 0x81690080
    cpu.mem_write(0x802594CC, struct.pack(">I", rand_context))
    cpu.mem_write(rand_context + 0x58, struct.pack(">I", 12345 + seed))
    cpu.mem_write(RNG_INDEX, struct.pack(">I", seed & 0xFFFFFFFF))
    table_rng = random.Random(seed ^ 0xD7F4)
    cpu.mem_write(RNG_TABLE, bytes(table_rng.getrandbits(8) for _ in range(RNG_TABLE_SIZE)))
    cpu.mem_write(INPUT, struct.pack(">III", SELF, r28, r29))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_28, r28)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_0 + 13, 0x802613A0)
    cpu.reg_write(UC_PPC_REG_0 + 22, flags)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def rng_state(machine):
    cpu = machine.cpu
    return bytes(cpu.mem_read(RNG_INDEX, 4)), bytes(cpu.mem_read(RNG_TABLE, RNG_TABLE_SIZE))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_c858_d7f4_gate")
    original = PowerPCMachine(dol, {"original": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    calls = {"items": []}

    def stop(cpu, address, size, data):
        if address == JOIN:
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    def intercept_d7f4(cpu, address, size, data):
        if address == 0x8004D7F4:
            calls["items"].append(cpu.reg_read(UC_PPC_REG_0 + 3))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    original.cpu.hook_add(UC_HOOK_CODE, stop)
    original.cpu.hook_add(UC_HOOK_CODE, intercept_d7f4)
    candidate.cpu.hook_add(UC_HOOK_CODE, intercept_d7f4)
    fault = {}
    def on_invalid(cpu, access, address, size, value, data):
        fault.update(address=hex(address), pc=hex(cpu.reg_read(UC_PPC_REG_PC)), size=size)
        return False
    original.cpu.hook_add(UC_HOOK_MEM_INVALID, on_invalid)
    rng = random.Random(0xC858)
    cases = []
    for state in (0, 1, 2, 3, 255):
        for player_state in (0, 0x62, 0x63, 0x64, 255):
            for fps in (0, 1, 30, 60, 255, 0xFFFFFFFF):
                for _ in range(4):
                    cases.append((state, player_state, fps,
                        rng.getrandbits(32), rng.getrandbits(32),
                        rng.choice((0, 1, 0x80, 0xFFFFFFFF))))
    for _ in range(500):
        cases.append((rng.randrange(256), rng.randrange(256), rng.getrandbits(32),
            rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32)))

    for index, case in enumerate(cases):
        seed = 0xC8580000 + index
        setup(original, case, seed)
        calls["items"] = []
        original.cpu.ctl_flush_tb()
        try:
            original.cpu.emu_start(START, STOP, count=100000)
        except Exception as error:
            raise AssertionError({"case": index, "input": case,
                "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC)), "fault": fault}) from error
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"case": index, "reason": "DOL did not reach C898",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_r28 = original.cpu.reg_read(UC_PPC_REG_28)
        expected_r29 = original.cpu.reg_read(UC_PPC_REG_29)
        expected_rng = rng_state(original)
        expected_calls = list(calls["items"])

        setup(candidate, case, seed)
        calls["items"] = []
        candidate.cpu.mem_write(OUTPUT, bytes(12))
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 3, INPUT)
        candidate.cpu.reg_write(UC_PPC_REG_0 + 4, OUTPUT)
        candidate.cpu.emu_start(candidate.symbols[NAME], STOP, count=100000)
        route, actual_r28, actual_r29 = struct.unpack(">III", candidate.cpu.mem_read(OUTPUT, 12))
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_rng = rng_state(candidate)
        actual_calls = list(calls["items"])
        if (route != JOIN or actual_r28 != expected_r28 or actual_r29 != expected_r29 or
                actual_self != expected_self or actual_rng != expected_rng or actual_calls != expected_calls):
            raise AssertionError({"case": index, "input": case,
                "route": hex(route), "r28_expected": hex(expected_r28), "r28_actual": hex(actual_r28),
                "r29_expected": hex(expected_r29), "r29_actual": hex(actual_r29),
                "self_diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:12],
                "rng_equal": expected_rng == actual_rng,
                "expected_calls": expected_calls, "actual_calls": actual_calls})

    source = ROOT / "research/player_combat_zero_target_c858_d7f4_gate.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_c858_d7f4_gate.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1, "routes": [hex(JOIN)],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [{"name": "func_8004D7F4", "address": "0x8004D7F4",
            "treatment": "intercepted identically at call boundary; callee is independently verified"}],
        "scope": "C858 state-2 and player-state 0x63 gate, halfword sentinel store, r29 bit-0 accumulation, D7F4 call target and C898 join. D7F4 internals are outside this path claim.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_c858_d7f4_gate.cpp": sha(source),
            "research/player_combat_zero_target_c858_d7f4_gate.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_c858_d7f4_gate.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_c858_d7f4_gate.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL C858 D7F4-gate comparisons")


if __name__ == "__main__":
    main()
