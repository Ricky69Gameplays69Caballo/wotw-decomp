"""Compare func_8004AFAC's environment target-data virtual dispatch with DOL."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_31,
                               UC_PPC_REG_30, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

NAME = "Func8004AFACEnvironmentTargetDispatchPath"
START, END = 0x8004B2A8, 0x8004B2F8
SELF, GAME = 0x81330000, 0x81000000
MANAGER, VTABLE, CALLBACK = 0x81200000, 0x81210000, 0x81E00000
GAME_GLOBAL = 0x801A5B44
REPORT = ROOT / "build/research/player-combat-environment-dispatch-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def install_hook(machine, calls, state):
    def hook(cpu, address, size, user):
        args = tuple(cpu.reg_read(register) for register in
                     (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5))
        calls.append(args)
        cpu.mem_write(args[2], bytes((state["output_byte"],)))
        cpu.reg_write(UC_PPC_REG_3, state["return_value"])
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    machine.cpu.hook_add(UC_HOOK_CODE, hook, begin=CALLBACK, end=CALLBACK)


def fixture(machine, args):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    (manager_present, selected_index, this_offset, return_value,
     output_byte, seed) = args
    rng = random.Random(seed)
    cpu.mem_write(SELF, bytes(rng.getrandbits(8) for _ in range(0x400)))
    cpu.mem_write(GAME, bytes(0x2E000))
    cpu.mem_write(MANAGER, bytes(0x100))
    cpu.mem_write(VTABLE, bytes(0x100))
    cpu.mem_write(SELF + 0x2C0, bytes((selected_index,)))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(GAME + 0x2D880, struct.pack(">I", MANAGER if manager_present else 0))
    if manager_present:
        cpu.mem_write(MANAGER, struct.pack(">I", VTABLE))
        cpu.mem_write(VTABLE + 0x50, struct.pack(">h", this_offset))
        cpu.mem_write(VTABLE + 0x54, struct.pack(">I", CALLBACK))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_30, 0x801A0000)
    # The preceding instruction at 0x8004B2A8 moves the selected byte from r0.
    cpu.reg_write(UC_PPC_REG_0, selected_index)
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
    original_state, candidate_state = {"return_value": 0, "output_byte": 0}, {"return_value": 0, "output_byte": 0}
    install_hook(original, original_calls, original_state)
    install_hook(candidate, candidate_calls, candidate_state)

    rng = random.Random(0x4B2A8)
    cases = []
    for index in range(512):
        manager_present = index % 4 != 0
        selected_index = (0, 1, 7, 127, 255)[index % 5]
        this_offset = rng.choice((-0x100, -0x20, 0, 0x18, 0x100))
        return_value = rng.choice((0, 1, 0xFF, 0x100, 0x12345678, 0xFFFFFFFF))
        output_byte = rng.randrange(256)
        cases.append((manager_present, selected_index, this_offset, return_value,
                      output_byte, 0x4B2A8 + index))

    for index, args in enumerate(cases):
        original_calls.clear()
        candidate_calls.clear()
        original_state["return_value"] = candidate_state["return_value"] = args[3]
        original_state["output_byte"] = candidate_state["output_byte"] = args[4]
        fixture(original, args)
        fixture(candidate, args)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, END, count=1000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_game = bytes(original.cpu.mem_read(GAME, 0x2E000))
        expected_manager = bytes(original.cpu.mem_read(MANAGER, 0x100))
        expected_vtable = bytes(original.cpu.mem_read(VTABLE, 0x100))

        candidate.call(NAME, SELF)
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_game = bytes(candidate.cpu.mem_read(GAME, 0x2E000))
        actual_manager = bytes(candidate.cpu.mem_read(MANAGER, 0x100))
        actual_vtable = bytes(candidate.cpu.mem_read(VTABLE, 0x100))
        if ((expected_self, expected_game, expected_manager, expected_vtable, original_calls) !=
                (actual_self, actual_game, actual_manager, actual_vtable, candidate_calls)):
            raise AssertionError({"case": index, "args": args,
                                  "expected_index": expected_self[0x2C0],
                                  "actual_index": actual_self[0x2C0],
                                  "expected_output": expected_self[0x2C1],
                                  "actual_output": actual_self[0x2C1],
                                  "calls": (original_calls, candidate_calls),
                                  "memory_equal": (expected_self == actual_self and
                                                   expected_game == actual_game and
                                                   expected_manager == actual_manager and
                                                   expected_vtable == actual_vtable)})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "path_cases": len(cases),
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_environment_dispatch.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "dependency_doubles": {"environment target-data virtual callback": {
            "address": f"0x{CALLBACK:08X}",
            "behavior": "records this/data/output arguments, writes a case-controlled output byte, and returns a case-controlled 32-bit value"}},
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; covers null/non-null manager branches, selected-byte wrapping, signed this adjustments, callback arguments/order, output-byte write and low-byte result accumulation. Callback internals and the following func_8004A714 branch are outside this path claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
