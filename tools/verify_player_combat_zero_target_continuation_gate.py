"""Verify zero-target countdown/class route selection in func_8004AFAC."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_25,
    UC_PPC_REG_27, UC_PPC_REG_30, UC_PPC_REG_31, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACZeroTargetContinuationGatePath"
START = 0x8004C1EC
ROUTES = (0x8004C224, 0x8004C2DC, 0x8004C418)
SELF, INPUT, OUTPUT = 0x81330000, 0x81E00000, 0x81D00000
FRAME = STACK - 0x90
REPORT = ROOT / "build/research/player-combat-zero-target-continuation-gate-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def setup(machine, case, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    target_class, cr25, cr27, countdown = case
    rng = random.Random(seed)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">f", instance, 0x1C, countdown)
    cpu.mem_write(SELF, bytes(instance))
    cpu.mem_write(INPUT, struct.pack(">IIII", SELF, target_class & 0xFFFFFFFF, cr25, cr27))
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_25, cr25)
    cpu.reg_write(UC_PPC_REG_27, cr27)
    cpu.reg_write(UC_PPC_REG_30, target_class & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_zero_target_continuation_gate")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    captured = {"route": None}

    def stop_at_route(cpu, address, size, data):
        if address in ROUTES:
            captured["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_route)
    rng = random.Random(0xC1EC)
    timers = (-float("inf"), -100.0, -1.0, -0.0001, -0.0, 0.0, 0.0001,
              1.0, float("inf"), float("nan"))
    classes = (-100, -8, -1, 0, 1, 2, 3, 4, 5, 6, 7, 8, 100,
               -0x80000000, 0x7FFFFFFF)
    cases = []
    for cls in classes:
        for timer in timers:
            for cr25 in (0, 0x80000000, 0x20000000, 0x40000000, 0xFFFFFFFF):
                for cr27 in (0, 0x80000000, 0x20000000, 0x40000000, 0xFFFFFFFF):
                    cases.append((cls, cr25, cr27, timer))
    for _ in range(2048):
        cls = rng.choice((rng.randint(-32, 32), -0x80000000, 0x7FFFFFFF))
        cr25, cr27 = rng.getrandbits(32), rng.getrandbits(32)
        timer = struct.unpack(">f", struct.pack(">I", rng.getrandbits(32)))[0]
        cases.append((cls, cr25, cr27, timer))

    for index, case in enumerate(cases):
        seed = 0xC1EC0000 + index
        setup(original, case, seed)
        captured["route"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=96)
        if captured["route"] is None:
            raise AssertionError({"case": index, "reason": "DOL reached no expected route",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))

        setup(candidate, case, seed)
        candidate.cpu.mem_write(OUTPUT, bytes(4))
        candidate.call(NAME, INPUT, OUTPUT, instruction_budget=128)
        route = struct.unpack(">I", candidate.cpu.mem_read(OUTPUT, 4))[0]
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        if route != captured["route"] or actual_self != expected_self:
            raise AssertionError({"case": index, "input": case,
                "expected_route": hex(captured["route"]), "actual_route": hex(route),
                "self_diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:16]})

    source = ROOT / "research/player_combat_zero_target_continuation_gate.cpp"
    linker_script = ROOT / "research/player_combat_zero_target_continuation_gate.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1, "routes": [hex(x) for x in ROUTES],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [],
        "scope": "Covers the zero-target timer nonnegative exit and CR-saved class routing from 0x8004C1EC to C224, C2DC, or C418. Compares exact route and confirms no instance mutation in this gate. Fixtures exhaust representative CR0 nibble states, class boundaries, positive/negative/zero/NaN/infinite timers, and randomized values. Downstream class-specific action logic is outside this path claim.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_zero_target_continuation_gate.cpp": sha(source),
            "research/player_combat_zero_target_continuation_gate.ld": sha(linker_script),
            "tools/verify_player_combat_zero_target_continuation_gate.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_zero_target_continuation_gate.elf", "elf_sha256": sha(elf),
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL zero-target continuation-gate comparisons")


if __name__ == "__main__":
    main()
