"""Compare grabability/state/owner flag filtering with pristine DOL code."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_23, UC_PPC_REG_24, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "FilterInvalidInputsGrabStateOwnerFlagsPath"
START, END = 0x80038958, 0x80038DF0
GRABABLE, CHARACTER_STATE_QUERY = 0x8003B7FC, 0x800482A8
SELF, OWNER, GAME, INFO = 0x81330000, 0x81340000, 0x81350000, 0x81390000
REPORT = ROOT / "build/research/player-input-grab-state-owner-flags-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, state, high, low, self_flags, owner_invulnerable, owner_flags, character_id, player_index, cooldown):
    cpu = machine.cpu
    cpu.mem_write(SELF, bytes(0x1000))
    cpu.mem_write(OWNER, bytes(0xB400))
    info = bytearray(0x20)
    info[0] = player_index
    info[3] = character_id
    cpu.mem_write(INFO, bytes(info))
    cpu.mem_write(0x801A5B44, struct.pack(">I", GAME))
    cpu.mem_write(SELF + 0x834, struct.pack(">I", OWNER))
    cpu.mem_write(SELF + 0x84C, struct.pack(">I", INFO))
    cpu.mem_write(SELF + 0x7E04, bytes((state,)))
    cpu.mem_write(SELF + 0x7DFC, struct.pack(">I", self_flags))
    cpu.mem_write(SELF + 0x92D, bytes((cooldown,)))
    cpu.mem_write(OWNER + 0xB3EC, bytes((owner_invulnerable,)))
    cpu.mem_write(OWNER + 0xB3E0, struct.pack(">I", owner_flags))
    cpu.reg_write(UC_PPC_REG_23, high)
    cpu.reg_write(UC_PPC_REG_24, low)
    cpu.reg_write(UC_PPC_REG_31, SELF)


def install_dependency(machine, state, address, result_key, log_key):
    def hook(cpu, address, size, user):
        state[log_key].append(cpu.reg_read(UC_PPC_REG_3))
        cpu.reg_write(UC_PPC_REG_3, state[result_key])
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    machine.cpu.hook_add(UC_HOOK_CODE, hook, begin=address, end=address)


def run_original(machine, args):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.mem_write(STACK + 0x34, struct.pack(">I", STOP))
    fixture(machine, *args[:7], args[9], args[10])
    cpu.ctl_flush_tb()
    cpu.emu_start(START, STOP, count=3000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"original stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_input_candidates")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_segment": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    original.cpu.mem_write(GAME, bytes(0x30000))
    candidate.cpu.mem_write(GAME, bytes(0x30000))
    states = [{"grabable": 0, "query": 0, "grab_calls": [], "query_calls": []},
              {"grabable": 0, "query": 0, "grab_calls": [], "query_calls": []}]
    for machine, state in ((original, states[0]), (candidate, states[1])):
        install_dependency(machine, state, GRABABLE, "grabable", "grab_calls")
        install_dependency(machine, state, CHARACTER_STATE_QUERY, "query", "query_calls")
    rng = random.Random(0x38958)
    cases = []
    state_ids = (0, 0x11, 0x1B, 0x2F, 0x3A, 0x3B, 0x10, 0x16, 0x32, 0xFF)
    self_flags_values = (0, 0x10, 0x8000, 0x8010, 0xFFFFFFFF)
    owner_flags_values = (0, 0x80, 0x800, 0x880, 0x00040000, 0x00040080, 0xFFFFFFFF)
    for state in state_ids:
        for self_flags in self_flags_values:
            for owner_flags in owner_flags_values:
                for grabable in (0, 1):
                    for character_id in (0, 9, 15):
                        for query_result in (0, 1):
                            cases.append((state, rng.getrandbits(32), rng.getrandbits(32), self_flags,
                                          (state + self_flags) & 0xFF, owner_flags,
                                          character_id, grabable, query_result,
                                          (state + self_flags + owner_flags) & 7, rng.randrange(256)))
    for _ in range(2048):
        cases.append((rng.randrange(256), rng.getrandbits(32), rng.getrandbits(32),
                      rng.getrandbits(32), rng.randrange(256), rng.getrandbits(32),
                      rng.randrange(256), rng.randrange(2), rng.randrange(2),
                      rng.randrange(8), rng.randrange(256)))
    for _ in range(1024):
        cases.append((rng.randrange(256), rng.getrandbits(32), rng.getrandbits(32) | (1 << 17),
                      rng.getrandbits(32), rng.randrange(256), rng.getrandbits(32),
                      rng.randrange(256), rng.randrange(2), rng.randrange(2),
                      rng.randrange(8), rng.randrange(256)))

    for index, args in enumerate(cases):
        state0, state1 = states
        state0["grabable"], state1["grabable"] = args[7], args[7]
        state0["query"], state1["query"] = args[8], args[8]
        for log_key in ("grab_calls", "query_calls"):
            state0[log_key].clear()
            state1[log_key].clear()
        run_original(original, args)
        fixture(candidate, *args[:7], args[9], args[10])
        candidate.call(NAME, SELF, 0, args[1], args[2])
        expected = (original.cpu.reg_read(UC_PPC_REG_3), original.cpu.reg_read(UC_PPC_REG_4))
        actual = (candidate.cpu.reg_read(UC_PPC_REG_3), candidate.cpu.reg_read(UC_PPC_REG_4))
        owner_outputs = (bytes(original.cpu.mem_read(OWNER + 0xB3D8, 8)),
                         bytes(candidate.cpu.mem_read(OWNER + 0xB3D8, 8)))
        cooldowns = (original.cpu.mem_read(SELF + 0x92D, 1), candidate.cpu.mem_read(SELF + 0x92D, 1))
        if (expected != actual or any(state0[k] != state1[k] for k in ("grab_calls", "query_calls"))
                or owner_outputs[0] != owner_outputs[1] or cooldowns[0] != cooldowns[1]):
            raise AssertionError({"case": index, "args": args,
                                  "expected": tuple(hex(x) for x in expected),
                                  "actual": tuple(hex(x) for x in actual),
                                  "owner_outputs": [x.hex() for x in owner_outputs],
                                  "cooldowns": [x.hex() for x in cooldowns],
                                  "calls": ({k: state0[k] for k in ("grab_calls", "query_calls")},
                                            {k: state1[k] for k in ("grab_calls", "query_calls")})})

    source = ROOT / "research/player_input_candidates.cpp"
    script = ROOT / "research/player_input_candidates.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_input_candidates.cpp": sha(source),
                          "research/player_input_candidates.ld": sha(script),
                          "tools/verify_player_input_grab_state_owner_flags_path.py": sha(Path(__file__))},
        "elf_path": "build/research/player_input_candidates.elf", "elf_sha256": sha(elf),
        "per_function": {NAME: len(cases)}, "compile_commands": commands,
        "scope": f"{len(cases):,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}; controls IsOtherPlayerGrabable and func_800482A8 identically in both executions and compares output words, owner input stores, cooldown state, and dependency arguments across state/flag/character cases."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
