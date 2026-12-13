"""Verify func_8004AFAC's conditional target-position helper dispatch."""
import hashlib
import json
import random
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_26, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "Func8004AFACTargetPositionHelperPath"
HELPER = 0x8004A714
START, END = 0x8004B2F8, 0x8004B320
SELF, POSITION = 0x81330000, 0x81400000
REPORT = ROOT / "build/research/player-combat-target-position-helper-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def install_hook(machine, calls, state):
    def hook(cpu, address, size, user):
        calls.append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        cpu.reg_write(UC_PPC_REG_3, state["result"])
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    machine.cpu.hook_add(UC_HOOK_CODE, hook, begin=HELPER, end=HELPER)


def fixture(machine, enabled, result, seed):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    rng = random.Random(seed)
    cpu.mem_write(SELF, bytes(rng.getrandbits(8) for _ in range(0x400)))
    cpu.mem_write(POSITION, bytes(rng.getrandbits(8) for _ in range(0x40)))
    cpu.mem_write(SELF + 0x2C1, bytes((enabled,)))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_26, POSITION)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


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
    original_state, candidate_state = {"result": 0}, {"result": 0}
    install_hook(original, original_calls, original_state)
    install_hook(candidate, candidate_calls, candidate_state)
    rng = random.Random(0xB2F8)
    return_values = (0, 1, 0x7F, 0x80, 0xFF, 0x100, 0x12345678, 0xFFFFFFFF)
    cases = [(rng.randrange(256), rng.choice(return_values), 0xB2F8 + i)
             for i in range(512)]
    for index, (enabled, result, seed) in enumerate(cases):
        original_calls.clear()
        candidate_calls.clear()
        original_state["result"] = candidate_state["result"] = result
        fixture(original, enabled, result, seed)
        fixture(candidate, enabled, result, seed)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=300)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_position = bytes(original.cpu.mem_read(POSITION, 0x40))
        candidate.call(NAME, SELF, POSITION)
        actual = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_position = bytes(candidate.cpu.mem_read(POSITION, 0x40))
        if (expected, expected_position, original_calls) != (actual, actual_position, candidate_calls):
            raise AssertionError({"case": index, "enabled": enabled, "result": result,
                                  "stored": (expected[0x2C2], actual[0x2C2]),
                                  "calls": (original_calls, candidate_calls)})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_target_position_helper.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "dependency_doubles": {"func_8004A714": {
            "address": f"0x{HELPER:08X}",
            "behavior": "records the original r3/r4 arguments and returns a controlled 32-bit value"}},
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; checks conditional helper call order/arguments, low-byte result storage at instance+0x2C2, and the disabled-flag 0xFF store. Helper internals are outside this path claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
