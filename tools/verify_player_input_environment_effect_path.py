"""Compare FilterInvalidInputs environment/effect dispatch with DOL dependencies."""
import hashlib
import json
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_23, UC_PPC_REG_24, UC_PPC_REG_31,
                               UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

NAME = "FilterInvalidInputsEnvironmentEffectPath"
START, END = 0x8003831C, 0x800383BC
SELF, OWNER, GAME = 0x81330000, 0x81340000, 0x81350000
ENV, POSITION, CHARACTER_INFO, EFFECT_SYSTEM = 0x81710000, 0x81730000, 0x81740000, 0x81750000
OBJECT_IN_RANGE, CREATE_EFFECT = 0x80031260, 0x8004DFCC
REPORT = ROOT / "build/research/player-input-environment-effect-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, result, object_type, character, player_index, high, low):
    cpu = machine.cpu
    cpu.mem_write(0x801A5B44, struct.pack(">I", GAME))
    game = bytearray(0x2D900)
    struct.pack_into(">I", game, 0x2D87C, ENV)
    struct.pack_into(">I", game, 0x2D888, EFFECT_SYSTEM)
    cpu.mem_write(GAME, bytes(game))
    cpu.mem_write(SELF, bytes(0x1000))
    cpu.mem_write(OWNER, bytes(0xB400))
    cpu.mem_write(ENV, bytes(0x3E50 + 3 * 0x1BB0 + 0x20))
    cpu.mem_write(POSITION, bytes(0x20))
    cpu.mem_write(CHARACTER_INFO, bytes(8))
    cpu.mem_write(SELF + 0x834, struct.pack(">I", OWNER))
    cpu.mem_write(SELF + 0x84C, struct.pack(">I", CHARACTER_INFO))
    cpu.mem_write(SELF + 0x89C, struct.pack(">I", POSITION))
    cpu.mem_write(OWNER + 0xAFD0, struct.pack(">f", 50.0))
    cpu.mem_write(OWNER + 0x87AC, b"\xcc")
    cpu.mem_write(CHARACTER_INFO + 2, bytes((player_index,)))
    cpu.mem_write(CHARACTER_INFO + 3, bytes((character,)))
    if result != 0x63:
        index = result & 0xFF
        cpu.mem_write(ENV + index * 0x1BB0 + 0x3E50, bytes((object_type,)))
    cpu.reg_write(UC_PPC_REG_23, high)
    cpu.reg_write(UC_PPC_REG_24, low)


def install_dependencies(machine, state):
    def hook(cpu, address, size, user):
        if address == OBJECT_IN_RANGE:
            args = (cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4),
                    cpu.reg_read(UC_PPC_REG_FPR1))
            state["log"].append((address, args))
            cpu.reg_write(UC_PPC_REG_3, state["returned_index"])
        else:
            args = (tuple(cpu.reg_read(UC_PPC_REG_3 + i) for i in range(7)),
                    cpu.reg_read(UC_PPC_REG_FPR1))
            state["log"].append((address, args))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    machine.cpu.hook_add(UC_HOOK_CODE, hook, begin=OBJECT_IN_RANGE, end=OBJECT_IN_RANGE)
    machine.cpu.hook_add(UC_HOOK_CODE, hook, begin=CREATE_EFFECT, end=CREATE_EFFECT)


def init_original(machine, high, low):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_23, high)
    cpu.reg_write(UC_PPC_REG_24, low)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    from ppc_harness import compile_cpp
    elf, _ = compile_cpp(zig, linker, "player_input_candidates")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_segment": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    dependency_states = [{"returned_index": 0x63, "log": []}, {"returned_index": 0x63, "log": []}]
    install_dependencies(original, dependency_states[0])
    install_dependencies(candidate, dependency_states[1])
    original.cpu.hook_add(UC_HOOK_CODE, lambda uc, pc, size, user: uc.emu_stop() if pc == END else None)
    cases = []
    # Index 0x100 exercises the original byte truncation before its object lookup.
    scenarios = [(ret, typ, char, player) for ret in (0x63, 0, 1, 2, 0x100)
                 for typ in (0, 3) for char in (2, 9) for player in (0, 1, 3)]
    for index, (returned_index, object_type, character, player_index) in enumerate(scenarios):
        high = (0x13579BDF * (index + 1)) & 0xFFFFFFFF
        low = (0x2468ACE1 ^ (index * 0x10201)) & 0xFFFFFFFF
        logs = ([], [])
        for machine, dep_state, log in ((original, dependency_states[0], logs[0]),
                                        (candidate, dependency_states[1], logs[1])):
            fixture(machine, returned_index, object_type, character, player_index, high, low)
            dep_state["returned_index"] = returned_index
            dep_state["log"] = log
        init_original(original, high, low)
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=5000)
        if original.cpu.reg_read(UC_PPC_REG_PC) != END:
            raise AssertionError(f"original stopped at {original.cpu.reg_read(UC_PPC_REG_PC):#x}")
        candidate_result = candidate.call(NAME, SELF, 0, high, low)
        if logs[0] != logs[1]:
            raise AssertionError({"scenario": scenarios[index], "original_calls": logs[0], "candidate_calls": logs[1]})
        expected_radius = struct.unpack(">Q", struct.pack(">d", 50.0))[0]
        if logs[0][0][1] != (ENV, POSITION, expected_radius):
            raise AssertionError(("ObjectInRange arguments", logs[0][0]))
        old = bytes(original.cpu.mem_read(SELF, 0x1000))
        new = bytes(candidate.cpu.mem_read(SELF, 0x1000))
        if old != new:
            mismatch = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
            raise AssertionError({"scenario": scenarios[index], "self_offset": hex(mismatch),
                                  "original": old[mismatch], "candidate": new[mismatch]})
        if bytes(original.cpu.mem_read(OWNER + 0x87A0, 0x20)) != bytes(candidate.cpu.mem_read(OWNER + 0x87A0, 0x20)):
            raise AssertionError(("owner output mismatch", scenarios[index]))
        if original.cpu.reg_read(UC_PPC_REG_23) != candidate.cpu.reg_read(UC_PPC_REG_3) or \
           original.cpu.reg_read(UC_PPC_REG_24) != candidate.cpu.reg_read(UC_PPC_REG_4):
            raise AssertionError(("input register outputs", scenarios[index]))
        if candidate.cpu.reg_read(UC_PPC_REG_1) != STACK:
            raise AssertionError("candidate stack pointer not restored")
        cases.append({"returned_object_index": returned_index, "object_type": object_type,
                      "character": character, "player_index": player_index,
                      "effect_calls": sum(addr == CREATE_EFFECT for addr, _ in logs[0])})

    source = ROOT / "research/player_input_candidates.cpp"
    script = ROOT / "research/player_input_candidates.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_input_candidates.cpp": sha(source),
                          "research/player_input_candidates.ld": sha(script),
                          "tools/verify_player_input_environment_effect_path.py": sha(Path(__file__))},
        "elf_path": "build/research/player_input_candidates.elf", "elf_sha256": sha(elf),
        "per_function": {NAME: len(cases)}, "cases": cases,
        "dependencies": {hex(OBJECT_IN_RANGE): "intercepted identically; call arguments logged and returned index controlled",
                         hex(CREATE_EFFECT): "intercepted identically; full GPR/FPR call arguments logged"},
        "scope": "60 DOL comparisons from 0x8003831C to 0x800383BC. Compares owner proximity byte, full 0x1000-byte animation object, owner output neighborhood, input high/low words, dependency call order/arguments and candidate stack. ObjectInRange and CreateEffect internals are outside the candidate scope and are identically intercepted. Cases cover no-object sentinel, object indices including byte truncation, valid/invalid object types, excluded character 9 and multiple player-index bytes."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
