"""Verify state-5 bomb audio/timer handling for nonzero-timer objects."""
import hashlib
import json
import random
import struct
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_5, UC_PPC_REG_FPR1, UC_PPC_REG_LR,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME, START = "Func80031FBCState5BombTimerPath", 0x80031FBC
BOMB_SERVICE, BOMB_SITE = 0x80031F18, 0x800325BC
SOUND_SERVICE, SOUND_SITE = 0x80060324, 0x800325F4
ENV, ENV_SIZE, TABLE, STRIDE, COUNT = 0x81300000, 0x60000, 0x22AC, 0x1BB0, 50
GAME, GAME_GLOBAL, INTERVAL = 0x81400000, 0x801A5B44, 0x800FC960
CHANNEL_OFFSET, CHANNEL = 0x2D88C, 0x814ABCDE
REPORT = ROOT / "build/research/environment-state5-bomb-timer-path-verification.json"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def run(machine, entry, active, interval, seed, classifier_calls, sound_calls):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0xA7000000 | (i << 12) | seed) & 0xFFFFFFFF)
    for i in range(25, 32):
        cpu.reg_write(UC_PPC_REG_FPR1 + i - 1, 0x3FF0000000000000 + i + seed)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    rng = random.Random(seed)
    body = bytearray(rng.randbytes(ENV_SIZE))
    for slot in range(COUNT):
        body[TABLE + slot * STRIDE + 0x1BA4] = 0
    for slot, timer, object_id in active:
        off = TABLE + slot * STRIDE
        body[off + 0x1BA4] = 5
        body[off + 0x1BA5] = object_id
        body[off + 0x1BA0:off + 0x1BA4] = struct.pack(">I", timer)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(GAME + CHANNEL_OFFSET, struct.pack(">I", CHANNEL))
    cpu.mem_write(INTERVAL, struct.pack(">I", interval))
    classifier_calls.clear(); sound_calls.clear()
    cpu.reg_write(UC_PPC_REG_3, ENV)
    cpu.ctl_flush_tb()
    cpu.emu_start(entry, STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("state-5 bomb timer path exceeded instruction budget")
    return (bytes(cpu.mem_read(ENV, ENV_SIZE)),
            tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)),
            tuple(cpu.reg_read(UC_PPC_REG_FPR1 + i - 1) for i in range(25, 32)),
            cpu.reg_read(UC_PPC_REG_1))

def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n')
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "environment_state5_bomb_timer_path")
    original = PowerPCMachine(dol, {"original": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    classifier_traces, sound_traces = [[], []], [[], []]
    def original_bomb(cpu, address, size, data):
        classifier_traces[0].append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        cpu.reg_write(UC_PPC_REG_3, 1)
        cpu.reg_write(UC_PPC_REG_PC, BOMB_SITE + 4)
    def candidate_bomb(cpu, address, size, data):
        classifier_traces[1].append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        cpu.reg_write(UC_PPC_REG_3, 1)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    original.cpu.hook_add(UC_HOOK_CODE, original_bomb, begin=BOMB_SITE, end=BOMB_SITE)
    candidate.cpu.hook_add(UC_HOOK_CODE, candidate_bomb, begin=BOMB_SERVICE, end=BOMB_SERVICE)
    def original_sound(cpu, address, size, data):
        sound_traces[0].append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4), cpu.reg_read(UC_PPC_REG_5)))
        cpu.reg_write(UC_PPC_REG_PC, SOUND_SITE + 4)
    def candidate_sound(cpu, address, size, data):
        sound_traces[1].append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4), cpu.reg_read(UC_PPC_REG_5)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    original.cpu.hook_add(UC_HOOK_CODE, original_sound, begin=SOUND_SITE, end=SOUND_SITE)
    candidate.cpu.hook_add(UC_HOOK_CODE, candidate_sound, begin=SOUND_SERVICE, end=SOUND_SERVICE)

    cases = []
    intervals = (1, 2, 3, 0x10, 0x100, 0x7FFFFFFF, 0xFFFFFFFF)
    for slot in range(COUNT):
        for interval in intervals:
            timers = {1, interval, 0x7FFFFFFF, 0xFFFFFFFF}
            if interval > 1: timers.add(interval - 1)
            if interval < 0xFFFFFFFF: timers.add(interval + 1)
            for timer in sorted(timers):
                cases.append(([(slot, timer, (slot * 29 + timer) & 0xFF)], interval))
    rng = random.Random(0x325F4)
    for _ in range(512):
        interval = rng.choice((1, 2, 5, 0x20, 0x100, 0x10000, 0x7FFFFFFF, 0xFFFFFFFF))
        active = [(slot, rng.randrange(1, 0xFFFFFFFF), rng.randrange(256))
                  for slot in rng.sample(range(COUNT), rng.randrange(1, 12))]
        cases.append((active, interval))
    for _ in range(64):
        interval = rng.choice((1, 3, 0x10, 0x100, 0xFFFF))
        active = [(slot, rng.randrange(1, 0xFFFFFFFF), rng.randrange(256))
                  for slot in rng.sample(range(COUNT), 8)]
        cases.append((active, interval))

    for n, (active, interval) in enumerate(cases):
        seed = 0xA7000 + n
        expected = run(original, START, active, interval, seed, classifier_traces[0], sound_traces[0])
        actual = run(candidate, candidate.symbols[NAME], active, interval, seed,
                     classifier_traces[1], sound_traces[1])
        expected_bomb = [(ENV, ENV + TABLE + slot * STRIDE) for slot, _, _ in sorted(active)]
        expected_sounds = [(CHANNEL, object_id, (timer // interval) & 0xFF)
                           for _, timer, object_id in sorted(active)]
        if (classifier_traces[0] != expected_bomb or classifier_traces[1] != expected_bomb or
                sound_traces[0] != expected_sounds or sound_traces[1] != expected_sounds or
                actual != expected):
            raise AssertionError(f"case {n}, active {active}, interval {interval:#x}: traces={classifier_traces}/{sound_traces}, output mismatch={actual != expected}")

    source, link, verifier = (ROOT / "research/environment_state5_bomb_timer_path.cpp",
                              ROOT / "research/environment_state5_bomb_timer_path.ld", Path(__file__))
    report = {"status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
              "scope": "Full pristine-DOL func_80031FBC loop for state-5 bombs with nonzero 32-bit timers; verifies classifier and timer-sound call arguments/order, unsigned timer/interval division and low-byte encoding, timer decrement, all 50 slots, randomized/multi-object inputs, full environment fixture, preserved GPR/FPR state, and stack. Classifier is forced true; timer-zero explosion/deactivation paths are excluded.",
              "candidate_symbol": NAME, "isolated_dependencies": {"bomb_classifier": "0x80031F18 forced true", "timer_sound_dispatch": "0x80060324"},
              "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                                str(source.relative_to(ROOT)): sha(source),
                                str(link.relative_to(ROOT)): sha(link),
                                str(verifier.relative_to(ROOT)): sha(verifier)},
              "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": sha(elf),
              "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))

if __name__ == "__main__":
    main()
