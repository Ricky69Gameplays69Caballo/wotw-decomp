"""Verify func_8004AFAC's post-query actor-state selection gate."""
import hashlib
import itertools
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_15,
                               UC_PPC_REG_18, UC_PPC_REG_24, UC_PPC_REG_31,
                               UC_PPC_REG_CR, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACPostQuerySelectRoute"
START = 0x8004B6CC
ROUTES = (0x8004B734, 0x8004B860, 0x8004B8FC)
SELF, OWNER = 0x81330000, 0x81400000
REPORT = ROOT / "build/research/player-combat-post-query-select-route-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reset(machine, actor_state, actor_mode, range_flag, owner_gate, player_gate, cr4_equal):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.mem_write(SELF, bytes(0x100))
    cpu.mem_write(OWNER, bytes(0x8800))
    cpu.mem_write(SELF + 0x64, struct.pack(">I", OWNER))
    cpu.mem_write(OWNER + 0x87AE, bytes((actor_state, actor_mode)))
    cpu.mem_write(STACK - 0x100, bytes(0x200))
    cpu.reg_write(UC_PPC_REG_1, STACK - 0x100)
    cpu.reg_write(UC_PPC_REG_15, player_gate)
    cpu.reg_write(UC_PPC_REG_18, owner_gate)
    cpu.reg_write(UC_PPC_REG_24, range_flag)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    # CR4 EQ is architectural bit 13. The original block sets CR7 itself.
    cpu.reg_write(UC_PPC_REG_CR, 0x2000 if cr4_equal else 0)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_paths")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    actual_route = {original: None}
    for machine in (original,):
        def stop_at_route(cpu, address, size, data):
            if address in ROUTES:
                actual_route[machine] = address
                cpu.reg_write(UC_PPC_REG_PC, STOP)
        machine.cpu.hook_add(UC_HOOK_CODE, stop_at_route,
                             begin=min(ROUTES), end=max(ROUTES))

    state_values = (0x63, 0xC7, 0, 7, 0xFF)
    mode_values = (7, 0, 6, 8)
    cases = list(itertools.product(state_values, mode_values,
                                   (0, 1), (0, 1), (0, 1), (0, 1)))
    rng = random.Random(0xB6CC)
    while len(cases) < 1024:
        cases.append((rng.choice(state_values + (rng.randrange(256),)),
                      rng.choice(mode_values + (rng.randrange(256),)),
                      rng.randrange(2), rng.randrange(2), rng.randrange(2), rng.randrange(2)))

    for index, case in enumerate(cases):
        actor_state, actor_mode, range_flag, owner_gate, player_gate, cr4_equal = case
        reset(original, *case)
        actual_route[original] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=100)
        expected = actual_route[original]
        if expected is None:
            raise AssertionError({"case": index, "reason": "DOL did not reach a recorded route",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC)), "input": case})

        reset(candidate, *case)
        observed = candidate.call(NAME, SELF, range_flag, owner_gate, player_gate, cr4_equal)
        if observed != expected:
            raise AssertionError({"case": index, "input": case,
                                  "expected": hex(expected), "actual": hex(observed)})

    source = ROOT / "research/player_combat_paths.cpp"
    linker_script = ROOT / "research/player_combat_paths.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "routes": [hex(route) for route in ROUTES],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/player_combat_paths.cpp": sha(source),
                          "research/player_combat_paths.ld": sha(linker_script),
                          "tools/verify_player_combat_post_query_select_route.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_paths.elf", "elf_sha256": sha(elf),
        "compile_commands": commands,
        "scope": f"{len(cases)} pristine-DOL route comparisons through the post-query owner-state gate at 0x{START:08X}; compares final destinations 0x8004B734, 0x8004B860, and 0x8004B8FC after the internal continuation at 0x8004B714. The following target-selection helper and branch bodies are outside scope."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
