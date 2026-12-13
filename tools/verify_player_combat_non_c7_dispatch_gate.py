"""Verify the non-C7 stored-target gate and shared dispatch setup."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_6,
    UC_PPC_REG_28, UC_PPC_REG_29, UC_PPC_REG_31, UC_PPC_REG_FPR0,
    UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACNonC7DispatchGatePath"
START = 0x8004BFE4
ROUTES = (0x8004C090, 0x8004C418)
SELF, GLOBAL, INPUT, OUTPUT = 0x81330000, 0x81400000, 0x81E00000, 0x81D00000
FRAME = STACK - 0x90
REPORT = ROOT / "build/research/player-combat-non-c7-dispatch-gate-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, state, r28, r29, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    instance = bytearray(random.Random(seed).getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", instance, 0x300, 0x12345678)
    cpu.mem_write(SELF, bytes(instance))
    global_data = bytearray(0x10000)
    global_data[0xB36C] = state  # r6 - 0x4c94
    cpu.mem_write(GLOBAL, bytes(global_data))
    cpu.mem_write(INPUT, struct.pack(">IIII", SELF, GLOBAL, r28, r29))
    cpu.mem_write(FRAME, bytes(0x100))
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_6, GLOBAL)
    cpu.reg_write(UC_PPC_REG_28, r28)
    cpu.reg_write(UC_PPC_REG_29, r29)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_non_c7_dispatch_gate")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    captured = {"route": None}

    def stop_at_route(cpu, address, size, data):
        if address in ROUTES:
            captured["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_route)
    rng = random.Random(0xBFE4)
    cases = [(state, rng.getrandbits(32), rng.getrandbits(32)) for state in range(256)]
    cases += [(rng.choice((0, 1, 2, 3, 0xFF)), rng.getrandbits(32), rng.getrandbits(32))
              for _ in range(1024)]
    for index, (state, r28, r29) in enumerate(cases):
        setup(original, state, r28, r29, 0xBFE40000 + index)
        captured["route"] = None
        original.cpu.reg_write(UC_PPC_REG_FPR0, 0)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=64)
        expected = (captured["route"], original.cpu.reg_read(UC_PPC_REG_28),
                    original.cpu.reg_read(UC_PPC_REG_29), original.cpu.reg_read(UC_PPC_REG_FPR0))
        if expected[0] is None:
            raise AssertionError({"case": index, "reason": "DOL reached no expected route"})

        setup(candidate, state, r28, r29, 0xBFE40000 + index)
        candidate.cpu.mem_write(OUTPUT, bytes(16))
        candidate.call(NAME, INPUT, OUTPUT, instruction_budget=128)
        route, actual28, actual29, f0bits = struct.unpack(">III f", candidate.cpu.mem_read(OUTPUT, 16))
        actual = (route, actual28, actual29, struct.unpack(">Q", struct.pack(">d", f0bits))[0])
        if actual != expected:
            raise AssertionError({"case": index, "state": state, "expected": expected,
                                  "actual": actual})

    source = ROOT / "research/player_combat_non_c7_dispatch_gate.cpp"
    linker_script = ROOT / "research/player_combat_non_c7_dispatch_gate.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1, "routes": [hex(x) for x in ROUTES],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [],
        "scope": "Covers the non-C7 0x8004BFE4 stored-target gate with a nonzero target field. Exhausts the global state byte and randomizes carried GPR values. Compares exact route, r28/r29 and f0 at the shared C090 join or C418 exit. The zero-target path through C010 is outside this path claim.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_non_c7_dispatch_gate.cpp": sha(source),
            "research/player_combat_non_c7_dispatch_gate.ld": sha(linker_script),
            "tools/verify_player_combat_non_c7_dispatch_gate.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_non_c7_dispatch_gate.elf", "elf_sha256": sha(elf),
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL non-C7 stored-target comparisons")


if __name__ == "__main__":
    main()
