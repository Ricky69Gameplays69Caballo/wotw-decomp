"""Compare the keyboard locomotion subset with the original PowerPC game code."""
import argparse
import hashlib
import json
import math
import random
import re
import struct
import tempfile
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_6,
                               UC_PPC_REG_31, UC_PPC_REG_FPR0,
                               UC_PPC_REG_MSR, UC_PPC_REG_PC)
from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, begin_report
from verify_textures import run, read_png

ANIM, OWNER = 0x81340000, 0x81380000
TABLE = 0x8017d03c


def f32(value):
    return struct.unpack(">f", struct.pack(">f", value))[0]


def fpr(cpu, index, value):
    cpu.reg_write(UC_PPC_REG_FPR0 + index, struct.unpack(">Q", struct.pack(">d", value))[0])


def reset_registers(cpu):
    for n in range(32):
        cpu.reg_write(UC_PPC_REG_0 + n, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def bounded(cpu, start, ends, budget=2000):
    def stop(uc, address, size, user):
        uc.emu_stop()
    handles = [cpu.hook_add(UC_HOOK_CODE, stop, begin=a, end=a) for a in ends]
    try:
        cpu.emu_start(start, STOP, count=budget)
        if cpu.reg_read(UC_PPC_REG_PC) not in ends:
            raise AssertionError(f"Original block {start:#x} did not reach its boundary: {cpu.reg_read(UC_PPC_REG_PC):#x}")
    finally:
        for handle in handles:
            cpu.hook_del(handle)


def initialize_states(cpu):
    # These halfwords are zero in the DOL. Execute the original constructor's
    # prefix-sum loop rather than reading an uninitialized transition table.
    reset_registers(cpu)
    bounded(cpu, 0x8003650c, (0x80036548,))
    bindings = {}
    for state, start, count, clip in ((7, 11, 24, 7), (8, 35, 23, 9), (9, 58, 22, 12)):
        data = bytes(cpu.mem_read(TABLE + state * 14, 14))
        if (struct.unpack_from(">H", data, 6)[0], data[4], data[8], data[9]) != (start, count, state, clip):
            raise AssertionError(f"Original locomotion binding changed: {state}")
        rows = bytes(cpu.mem_read(0x8017f53e + start * 6, count * 6))
        motion_rows = [list(rows[i:i+6]) for i in range(0, len(rows), 6) if rows[i] in (21, 22, 23)]
        bindings[state] = {"clip": clip, "transition_start": start, "rows": motion_rows}
    return bindings


def original_speed(cpu, stat):
    reset_registers(cpu)
    cpu.reg_write(UC_PPC_REG_31, OWNER + 0x20000)
    cpu.mem_write(OWNER + 0x1b2d4, bytes((stat,)))
    bounded(cpu, 0x800419f4, (0x80041a3c,))
    return struct.unpack(">d", struct.pack(">Q", cpu.reg_read(UC_PPC_REG_FPR0)))[0]


def original_frame(cpu, state, frame, frames, strength):
    reset_registers(cpu)
    cpu.reg_write(UC_PPC_REG_31, ANIM)
    cpu.reg_write(UC_PPC_REG_6, 0)
    cpu.mem_write(ANIM + 0x834, struct.pack(">I", OWNER))
    cpu.mem_write(ANIM + 0x7dec, struct.pack(">f", frame))
    cpu.mem_write(ANIM + 0x7dfa, struct.pack(">H", frames))
    cpu.mem_write(ANIM + 0x7dfc, bytes(4))
    cpu.mem_write(ANIM + 0x7e04, bytes((state,)))
    fpr(cpu, 30, strength)
    fpr(cpu, 31, .5)
    bounded(cpu, 0x8003a2ac, (0x8003a39c, 0x8003a488))
    return struct.unpack(">f", cpu.mem_read(ANIM + 0x7dec, 4))[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe", type=Path, required=True)
    args = parser.parse_args()
    report_path = ROOT / "build/pc/player-motion-verification.json"
    begin_report(report_path)
    native, _, sha = validate_native_build(args.native_exe)
    root = ROOT / "game/assets/files"
    dol = Dol(ROOT / "baserom.dol")
    machine = PowerPCMachine(dol, {"state": (0x800394bc, "gpr")})
    cpu = machine.cpu
    bindings = initialize_states(cpu)

    def candidate(stat=50, state=9, mask=0, frame=0, frames=20, strength=0):
        return json.loads(run(native, "--player-motion-case", stat, state, mask, format(frame, ".9g"), frames, format(strength, ".9g")))

    state_cases = 0
    for state in (7, 8, 9):
        for mask in range(8):
            input_bits = mask << 21
            cpu.mem_write(ANIM + 0x7e04, bytes((state,)))
            target = machine.call("state", ANIM, 0, 0, input_bits, 255)
            target = state if target == 255 else target
            actual = candidate(state=state, mask=input_bits)
            if actual["state"] != target or actual["clip"] != bindings[target]["clip"]:
                raise AssertionError(f"State transition differs: state {state}, mask {input_bits:#x}: {actual}, expected {target}")
            state_cases += 1

    speeds = []
    for stat in range(256):
        expected = original_speed(cpu, stat)
        actual = candidate(stat=stat)["speed_limit"]
        if f32(actual) != expected:
            raise AssertionError(f"Speed statistic {stat}: native {actual}, original {expected}")
        speeds.append(expected)
    tom_stat, jerry_stat = dol.read(0x8017d468, 1)[0], dol.read(0x8017d468 + 0xd8, 1)[0]
    if (tom_stat, jerry_stat, speeds[tom_stat], speeds[jerry_stat]) != (50, 90, 1.0, f32(1.2)):
        raise AssertionError("Original Tom/Jerry speed stats changed")

    frame_cases = 0
    rng = random.Random(0x544a)
    max_error = 0
    durations = json.loads(run(native, "--character-animations", root))["characters"]
    clock_lengths = {c["name"]: {s: next(x["source_frames"] for x in c["clips"] if x["id"] == bindings[s]["clip"])
                               for s in (7, 8, 9)} for c in durations}
    for character, states in clock_lengths.items():
        for state, frames in states.items():
            for strength in (0, .01, .1, .25, .5, .9, 1):
                for frame in (0, .5, 3.125, frames-1, f32(frames-.6), f32(frames-.600001), frames):
                    strength = f32(strength)
                    expected = original_frame(cpu, state, frame, frames, strength)
                    actual = f32(candidate(state=state, frame=frame, frames=frames, strength=strength)["frame"])
                    error = abs(actual - expected)
                    max_error = max(max_error, error)
                    if error > .000004:
                        raise AssertionError(f"{character} state {state} frame {frame}, strength {strength}: native {actual}, original {expected}")
                    frame_cases += 1
            # Stateful clocks cover several wraps with keyboard strengths.
            for strength in (0.5, 1.0):
                value = 0.0
                for tick in range((frames*2-1)*3):
                    expected = original_frame(cpu, state, value, frames, strength)
                    actual = f32(candidate(state=state, frame=value, frames=frames, strength=strength)["frame"])
                    if actual != expected:
                        raise AssertionError(f"Stateful {character} clock differs at {tick}: {actual}, {expected}")
                    value = expected
                    frame_cases += 1
            for _ in range(24):
                strength, frame = f32(rng.random()), f32(rng.uniform(0, frames))
                expected = original_frame(cpu, state, frame, frames, strength)
                actual = f32(candidate(state=state, frame=frame, frames=frames, strength=strength)["frame"])
                max_error = max(max_error, abs(actual - expected))
                if abs(actual - expected) > .000004:
                    raise AssertionError("Random locomotion clock differs from original")
                frame_cases += 1

    rejected = 0
    valid = ["50", "9", "0", "0", "20", "1"]
    for index, bad in ((0, "256"), (0, "-1"), (0, "4294967296"), (1, "6"), (1, "10"),
                       (2, "1"), (2, "-1"), (3, "nan"), (3, "inf"), (3, "-1"),
                       (4, "0"), (4, "513"), (5, "nan"), (5, "1.001"), (5, "-0.1")):
        arguments = valid.copy()
        arguments[index] = bad
        run(native, "--player-motion-case", *arguments, expected_code=25)
        rejected += 1
    controls = run(native, "--player-controls-test", root)
    count = re.search(r"checks passed: (\d+)", controls)
    if not count or int(count.group(1)) < 980:
        raise AssertionError("Native trajectory/input/floor checks did not finish")
    window_path = ROOT / "build/research/player-controls-window.png"
    window = run(native, "--player-controls-window-test", root, window_path)
    if "Native held-key movement changed Tom position" not in window or read_png(window_path)[:2] != (1180, 650):
        raise AssertionError("Held-key Win32 movement test did not finish")
    integrated_path = ROOT / "build/research/player-controls-quick-window.png"
    integrated_window = run(native, "--quick-player-window-test", root, integrated_path)
    if "Quick Game Win32 arena entry and held-key player routing passed" not in integrated_window or read_png(integrated_path)[:2] != (1180, 650):
        raise AssertionError("Quick Game held-key window routing did not finish")
    integration = run(native, "--quick-game-test", root, ROOT / "build/research/player-controls-quick-game.png")
    if "Quick Game" not in integration:
        raise AssertionError("Quick Game integration test did not finish")
    with tempfile.TemporaryDirectory(prefix="wotw-motion-") as folder:
        for bad in ("-1,0", "2,0", "0,nan", "0,-1", "0,3.01", "0,1,7"):
            run(native, "--export-player-controls", root, bad, Path(folder)/"bad.png", expected_code=25)
            rejected += 1

    sources = ["tools/verify_player_motion.py", "tools/ppc_harness.py", "port/player_motion.cpp", "port/player_motion.h",
               "port/kitchen_map.cpp", "port/kitchen_map.h", "port/texture_window.cpp", "port/gmf_textures.h",
               "port/core_host.cpp", "port/frontend.cpp", "port/quick_screen.cpp"]
    assets = ["GFX/KITCHEN/kitchen_map.bin", "GFX/KITCHEN/KITCHEN.gmf", "GFX/KITCHEN/healthy.gmf"]
    assets += ["GFX/CAST/"+p+s for p in ("TOM/tom", "JERRY/JERRY") for s in (".GCD", ".wcm", ".wca", ".wcb")]
    report = {"status": "passed", "dol_sha1": dol.sha1, "executable_sha256": sha,
              "bindings": bindings, "speed_cases": 256, "transition_cases": state_cases,
              "clock_cases": frame_cases, "max_clock_error": max_error, "source_frames": clock_lengths,
              "characters": {"Tom": {"stat": tom_stat, "speed_limit_per_tick": speeds[tom_stat]},
                             "Jerry": {"stat": jerry_stat, "speed_limit_per_tick": speeds[jerry_stat]}},
              "control_checks": int(count.group(1)), "malformed_cases_rejected": rejected,
              "window_verified": True, "window": window.strip(), "integrated_window": integrated_window.strip(), "integration": integration.strip(),
              "source_sha256": {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
              "assets": {p: hashlib.sha256((root/p).read_bytes()).hexdigest() for p in assets},
              "scope": "Original normal unarmed idle/walk/run transition rows, speed caps and animation clock; native keyboard trajectory/input integration with a conservative guard from the rendered fighting floor. Normal jumps have a separate original-code verifier. Full original acceleration, collision, combat, analog/controller input, AI and facial animation remain pending."}
    report_path.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(f"Player motion passed: {state_cases} original transitions, 256 original speed caps, {frame_cases} original clock cases (max error {max_error:.9g}), {count.group(1)} native control checks, Win32 and Quick Game integration.")


if __name__ == "__main__":
    main()
