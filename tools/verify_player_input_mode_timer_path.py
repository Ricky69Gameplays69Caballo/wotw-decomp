"""Compare the event/state/cooldown input-filter segment with pristine DOL code."""
import hashlib
import json
import random
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_23, UC_PPC_REG_24, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "FilterInvalidInputsModeAndTimerPath"
START, END = 0x800383BC, 0x800385B0
SELF, OWNER = 0x81330000, 0x81340000
FPS = 0x800FC960
REPORT = ROOT / "build/research/player-input-mode-timer-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fixture(machine, state, high, low, flag, mode, event_state, invulnerable, timer, delay, fps):
    cpu = machine.cpu
    cpu.mem_write(SELF + 0x834, struct.pack(">I", OWNER))
    cpu.mem_write(SELF + 0x7DF8, b"\xa5\x5a\x3c\xc3" + bytes(0x18))
    cpu.mem_write(SELF + 0x7E04, bytes((state,)))
    cpu.mem_write(SELF + 0x7DFC, struct.pack(">I", flag))
    cpu.mem_write(SELF + 0x942, bytes((timer,)))
    cpu.mem_write(SELF + 0x92D, bytes((delay,)))
    cpu.mem_write(OWNER + 0x87AF, bytes((mode,)))
    cpu.mem_write(OWNER + 0x87AD, bytes((event_state,)))
    cpu.mem_write(OWNER + 0xB3EC, bytes((invulnerable,)))
    cpu.mem_write(FPS, struct.pack(">I", fps))
    cpu.mem_write(SELF + 0x92B, b"\x19\x28" + bytes(0x23))
    cpu.reg_write(UC_PPC_REG_23, high)
    cpu.reg_write(UC_PPC_REG_24, low)


def init_original(machine, *args):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    fixture(machine, *args)
    cpu.ctl_flush_tb()
    cpu.emu_start(START, STOP, count=1000)
    if cpu.reg_read(UC_PPC_REG_PC) != END:
        raise AssertionError(f"original stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    from ppc_harness import compile_cpp
    elf, commands = compile_cpp(zig, linker, "player_input_candidates")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {"original_segment": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    def stop_at_end(uc, pc, size, user):
        if pc == END:
            uc.emu_stop()
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_end)

    rng = random.Random(0x383BC)
    masks = [0, 1, 2, 4, 0x20, 0xE0, 0x80000, 0x100000, 0x80000000,
             0x80100005, 0xFFFFFFFF]
    fixtures = []
    for state in range(256):
        for mask in masks:
            fixtures.append((state, 0xA55A1234, mask))
    for _ in range(1280):
        fixtures.append((rng.randrange(256), rng.getrandbits(32), rng.getrandbits(32)))

    cases = 0
    for index, (state, high, low) in enumerate(fixtures):
        flag = (0x00080000 if index % 3 == 0 else 0) | (rng.getrandbits(32) & 0xFFFEFFFF)
        mode = (7 if index % 4 == 0 else (index % 9))
        event_state = (2 if index % 5 == 0 else index % 4)
        invulnerable = (1 if index % 7 == 0 else 0)
        timer, delay = ((index % 4), ((index // 3) % 6))
        fps = (24, 30, 31, 60)[index % 4]
        args = (state, high, low, flag, mode, event_state, invulnerable, timer, delay, fps)
        init_original(original, *args)
        fixture(candidate, *args)
        candidate.cpu.reg_write(UC_PPC_REG_1, STACK)
        candidate.cpu.reg_write(UC_PPC_REG_LR, STOP)
        candidate.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        candidate.cpu.reg_write(UC_PPC_REG_31, SELF)
        candidate_result = candidate.call(NAME, SELF, 0, high, low)

        expected = (original.cpu.reg_read(UC_PPC_REG_23), original.cpu.reg_read(UC_PPC_REG_24))
        actual = (candidate.cpu.reg_read(UC_PPC_REG_3), candidate.cpu.reg_read(UC_PPC_REG_4))
        if expected != actual:
            raise AssertionError({"index": index, "state": state, "high": hex(high), "low": hex(low),
                                  "expected": tuple(hex(x) for x in expected),
                                  "actual": tuple(hex(x) for x in actual)})
        for offset, size in ((0x7DF8, 0x1C), (0x92B, 0x25)):
            a = bytes(original.cpu.mem_read(SELF + offset, size))
            b = bytes(candidate.cpu.mem_read(SELF + offset, size))
            if a != b:
                mismatch = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
                raise AssertionError({"index": index, "args": args, "state": state, "offset": hex(offset + mismatch),
                                      "original": a[mismatch], "candidate": b[mismatch]})
        if candidate.cpu.reg_read(UC_PPC_REG_1) != STACK:
            raise AssertionError("candidate stack pointer not restored")
        cases += 1

    source = ROOT / "research/player_input_candidates.cpp"
    script = ROOT / "research/player_input_candidates.ld"
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_input_candidates.cpp": sha(source),
                          "research/player_input_candidates.ld": sha(script),
                          "tools/verify_player_input_mode_timer_path.py": sha(Path(__file__))},
        "elf_path": "build/research/player_input_candidates.elf", "elf_sha256": sha(elf),
        "per_function": {NAME: cases},
        "compile_commands": commands,
        "scope": f"{cases:,} pristine-DOL comparisons from 0x{START:08X} to 0x{END:08X}. Covers event-mode and animation-state input masking, owner mode/state gates, the state-12 flag, timer/cooldown expiration, FPS-derived cooldown lengths, and original output words. Compares the relevant object bytes and restored candidate stack. No external dependency is called in this segment."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": cases, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
