"""Differentially execute the complete FilterInvalidInputs routine."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK, compile_cpp
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_23, UC_PPC_REG_24,
                               UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

NAME = "FilterInvalidInputsWholeCandidate"
DOL_FUNCTION = "FilterInvalidInputs__11CPlayerAnimUl"
START, END = 0x8003823C, 0x80038DF0
OBJECT_IN_RANGE, CREATE_EFFECT = 0x80031260, 0x8004DFCC
GRABABLE, CHARACTER_STATE_QUERY = 0x8003B7FC, 0x800482A8
SELF, OWNER, GAME = 0x81330000, 0x81340000, 0x81350000
ENV, POSITION, INFO, EFFECT_SYSTEM = 0x81710000, 0x81730000, 0x81740000, 0x81750000
REPORT = ROOT / "build/research/filter-invalid-inputs-full-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, args):
    (high, low, state, flags, owner_mode, mode, event_state, character,
     player_index, owner_flags, invulnerable, gate, distance_bits, distance_gate,
     timer, delay, fps, range_result, object_type, grabable, state_query) = args
    cpu = machine.cpu
    cpu.mem_write(SELF, bytes(0x1000))
    cpu.mem_write(OWNER, bytes(0xB400))
    cpu.mem_write(GAME, bytes(0x2E000))
    cpu.mem_write(ENV, bytes(0x3E60 + 3 * 0x1BB0))
    cpu.mem_write(POSITION, bytes(0x20))
    info = bytearray(0x20)
    info[0], info[2], info[3] = player_index, player_index, character
    cpu.mem_write(INFO, bytes(info))
    cpu.mem_write(SELF + 0x834, struct.pack(">I", OWNER))
    cpu.mem_write(SELF + 0x84C, struct.pack(">I", INFO))
    cpu.mem_write(SELF + 0x89C, struct.pack(">I", POSITION))
    cpu.mem_write(SELF + 0x7DF8, b"\xa5\x5a\x3c\xc3" + bytes(0x18))
    cpu.mem_write(SELF + 0x7E04, bytes((state,)))
    cpu.mem_write(SELF + 0x7DFC, struct.pack(">I", flags))
    cpu.mem_write(SELF + 0x942, bytes((timer,)))
    cpu.mem_write(SELF + 0x92D, bytes((delay,)))
    cpu.mem_write(OWNER + 0x87AE, bytes((owner_mode,)))
    cpu.mem_write(OWNER + 0x87AF, bytes((mode,)))
    cpu.mem_write(OWNER + 0x87AD, bytes((event_state,)))
    cpu.mem_write(OWNER + 0x87AC, b"\xcc")
    cpu.mem_write(OWNER + 0x87A8, struct.pack(">I", gate))
    cpu.mem_write(OWNER + 0x87D4, struct.pack(">I", distance_bits))
    cpu.mem_write(OWNER + 0x87D8, struct.pack(">I", distance_gate))
    cpu.mem_write(OWNER + 0xAFD0, struct.pack(">f", 50.0))
    cpu.mem_write(OWNER + 0xB3E0, struct.pack(">I", owner_flags))
    cpu.mem_write(OWNER + 0xB3EC, bytes((invulnerable,)))
    cpu.mem_write(0x801A5B44, struct.pack(">I", GAME))
    cpu.mem_write(GAME + 0x2D87C, struct.pack(">I", ENV))
    cpu.mem_write(GAME + 0x2D888, struct.pack(">I", EFFECT_SYSTEM))
    cpu.mem_write(0x800FC960, struct.pack(">I", fps))
    if range_result != 0x63:
        cpu.mem_write(ENV + (range_result & 0xFF) * 0x1BB0 + 0x3E50,
                      bytes((object_type,)))
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, SELF)
    cpu.reg_write(UC_PPC_REG_4, 0)
    cpu.reg_write(UC_PPC_REG_0 + 5, high)
    cpu.reg_write(UC_PPC_REG_0 + 6, low)


def install_hooks(machine, state):
    def hook(cpu, address, size, user):
        if address == OBJECT_IN_RANGE:
            state["calls"].append((address, cpu.reg_read(UC_PPC_REG_3),
                                   cpu.reg_read(UC_PPC_REG_4), cpu.reg_read(UC_PPC_REG_FPR1)))
            cpu.reg_write(UC_PPC_REG_3, state["range_result"])
        elif address == CREATE_EFFECT:
            state["calls"].append((address, tuple(cpu.reg_read(UC_PPC_REG_3 + i) for i in range(7)),
                                   cpu.reg_read(UC_PPC_REG_FPR1)))
        elif address == GRABABLE:
            state["calls"].append((address, cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_3, state["grabable"])
        else:
            state["calls"].append((address, cpu.reg_read(UC_PPC_REG_3)))
            cpu.reg_write(UC_PPC_REG_3, state["state_query"])
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    for address in (OBJECT_IN_RANGE, CREATE_EFFECT, GRABABLE, CHARACTER_STATE_QUERY):
        machine.cpu.hook_add(UC_HOOK_CODE, hook, begin=address, end=address)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_input_candidates")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_function": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    states = [{"calls": []}, {"calls": []}]
    install_hooks(original, states[0])
    install_hooks(candidate, states[1])
    trace = []
    def trace_code(cpu, pc, size, user):
        if pc in (0x8003831C, 0x800383BC, 0x80038554, 0x80038558, 0x80038570, 0x80038D84, 0x80038D8C, 0x80038D98):
            trace.append((pc, cpu.reg_read(UC_PPC_REG_23), cpu.reg_read(UC_PPC_REG_24), cpu.mem_read(SELF + 0x92D, 1)[0]))
    original.cpu.hook_add(UC_HOOK_CODE, trace_code)
    candidate_trace = []
    mode_timer_entry = candidate.symbols["FilterInvalidInputsModeAndTimerPath"]
    candidate.cpu.hook_add(UC_HOOK_CODE,
        lambda cpu, pc, size, user: candidate_trace.append((cpu.reg_read(UC_PPC_REG_0 + 5), cpu.reg_read(UC_PPC_REG_0 + 6), cpu.mem_read(SELF + 0x92D, 1)[0]))
        if pc == mode_timer_entry else None, begin=mode_timer_entry, end=mode_timer_entry)
    rng = random.Random(0x3823C)
    cases = []
    range_results = (0x63, 0, 1, 2, 0x100)
    for index in range(512):
        result = range_results[index % len(range_results)]
        cases.append((rng.getrandbits(32), rng.getrandbits(32), index % 256,
                      rng.getrandbits(32), (0, 99)[index % 2], index % 9,
                      index % 4, (2, 9, 15)[index % 3], index % 4,
                      (0, 0x80, 0x800, 0x00040000, 0x00040080)[index % 5],
                      (0, 1)[index % 2], (0, 1, 0x1234)[index % 3],
                      struct.unpack(">I", struct.pack(">f", (-100.0, 0.0, 10.0, 100.0)[index % 4]))[0],
                      (0, 1)[index % 2], index % 4, (index // 2) % 6,
                      (24, 30, 31, 60)[index % 4], result, (0, 3)[index % 2],
                      (0, 1)[index % 2], (0, 1)[(index // 3) % 2]))
    for _ in range(1024):
        result = rng.choice(range_results)
        cases.append((rng.getrandbits(32), rng.getrandbits(32), rng.randrange(256),
                      rng.getrandbits(32), rng.choice((0, 7, 99)), rng.choice((0, 1, 2, 3, 4, 7, 99)),
                      rng.randrange(4), rng.choice((2, 9, 15)), rng.randrange(4),
                      rng.getrandbits(32), rng.randrange(2), rng.getrandbits(32),
                      struct.unpack(">I", struct.pack(">f", rng.uniform(-100, 100)))[0],
                      rng.getrandbits(32), rng.randrange(4), rng.randrange(6),
                      rng.choice((24, 30, 31, 60)), result, rng.choice((0, 3)),
                      rng.randrange(2), rng.randrange(2)))

    for index, args in enumerate(cases):
        trace.clear()
        candidate_trace.clear()
        for state in states:
            state["calls"].clear()
            state["range_result"], state["grabable"], state["state_query"] = args[17], args[19], args[20]
        fixture(original, args)
        original.cpu.ctl_flush_tb()
        try:
            original.cpu.emu_start(START, STOP, count=10000)
        except Exception as error:
            raise AssertionError({"case": index, "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC)),
                                  "calls": states[0]["calls"], "args": args}) from error
        if original.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError(f"original stopped at {original.cpu.reg_read(UC_PPC_REG_PC):#x}")
        fixture(candidate, args)
        candidate.call(NAME, SELF, 0, args[0], args[1])
        actual = (candidate.cpu.reg_read(UC_PPC_REG_3), candidate.cpu.reg_read(UC_PPC_REG_4))
        expected = (original.cpu.reg_read(UC_PPC_REG_3), original.cpu.reg_read(UC_PPC_REG_4))
        if expected != actual or states[0]["calls"] != states[1]["calls"]:
            raise AssertionError({"case": index, "args": args,
                                  "expected": tuple(hex(x) for x in expected),
                                  "actual": tuple(hex(x) for x in actual),
                                  "original_calls": states[0]["calls"],
                                  "candidate_calls": states[1]["calls"]})
        for address, size in ((SELF, 0x1000), (OWNER + 0x87A8, 0x38), (OWNER + 0xB3D8, 8)):
            old = bytes(original.cpu.mem_read(address, size))
            new = bytes(candidate.cpu.mem_read(address, size))
            if old != new:
                mismatch = next(i for i, (x, y) in enumerate(zip(old, new)) if x != y)
                raise AssertionError({"case": index, "args": args, "memory": hex(address + mismatch),
                                      "original": old[mismatch], "candidate": new[mismatch],
                                      "trace": [(hex(pc), hex(high), hex(low), delay) for pc, high, low, delay in trace],
                                      "candidate_mode_entry": [(hex(h), hex(l), d) for h, l, d in candidate_trace]})

    source = ROOT / "research/player_input_candidates.cpp"
    script = ROOT / "research/player_input_candidates.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_input_candidates.cpp": sha(source),
                          "research/player_input_candidates.ld": sha(script),
                          "tools/verify_filter_invalid_inputs_full.py": sha(Path(__file__))},
        "elf_path": "build/research/player_input_candidates.elf", "elf_sha256": sha(elf),
        "per_function": {DOL_FUNCTION: len(cases)},
        "per_function_addresses": {DOL_FUNCTION: START},
        "candidate_symbol": NAME, "compile_commands": commands,
        "scope": f"{len(cases):,} full-function pristine-DOL executions from 0x{START:08X} through return; compares input words, the complete animation object, owner output neighborhoods, and ordered dependency arguments/results."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
