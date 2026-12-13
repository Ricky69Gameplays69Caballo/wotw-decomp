"""Differentially verify the COSD player-marker and Berserk HUD renderer."""
import hashlib
import json
import struct
from pathlib import Path

from build_player_verification import build_player_verification
from dol import Dol
from ppc_harness import ROOT
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_4, UC_PPC_REG_5,
                               UC_PPC_REG_FPR1)
from verify_player import PlayerMachine, STACK

ADDRESS = 0x80060C4C
SPAN = 1688
FUNCTIONS = {"func_80060C4C": (ADDRESS, None)}
REPORT = ROOT / "build/research/hud-render-verification.json"
GLOB = 0x81380000
HUD = 0x816B5000


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    build_player_verification()
    elf = ROOT / "build/research/player_candidates.elf"
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PlayerMachine(dol, FUNCTIONS, elf=elf, use_original_symbols=True)
    candidate = PlayerMachine(dol, FUNCTIONS, elf=elf)
    machines = (original, candidate)

    # Restrict this case to one marker draw: active timer at its terminal value
    # suppresses ALRM, and the per-player repeated-icon count is zero.
    for machine in machines:
        cpu = machine.cpu
        # The live game initializes this frame-rate global during startup;
        # provide its normal 60 Hz runtime value in the isolated harness.
        cpu.mem_write(0x8010C960, struct.pack(">I", 60))
        cpu.mem_write(0x801A5B44, struct.pack(">I", GLOB))
        cpu.mem_write(0x801A5C98, b"\0")
        cpu.mem_write(HUD, bytes(0x1100))
        cpu.mem_write(HUD + 0x664, struct.pack(">f", 45.0))
        cpu.mem_write(HUD + 0x6AC + 0x15 * 4, struct.pack(">I", 0x81700000))
        cpu.mem_write(HUD + 0x98C + 3 * 4, struct.pack(">I", 0x40))
        player = GLOB + 0x520
        cpu.mem_write(player + 0xB385, b"\0")
        cpu.mem_write(player + 0xB386, b"\0")
        cpu.mem_write(player + 0xB380, b"\0")
        cpu.mem_write(GLOB + 0x2C0, b"\0")
        timer = player + 0x87BC
        cpu.mem_write(timer + 0x18, struct.pack(">f", 100.0))
        cpu.mem_write(timer + 0x1C, struct.pack(">I", 0))
        cpu.mem_write(timer + 0x20, struct.pack(">h", 0))
        cpu.mem_write(HUD + 0x2C, b"\0")

    original.cpu.mem_write(ADDRESS, dol.read(ADDRESS, SPAN))
    original.cpu.ctl_flush_tb()

    helpers = (0x800B41FC, 0x800B44EC, 0x800B42EC)
    traces = [[], []]
    for machine_index, machine in enumerate(machines):
        for helper in helpers:
            machine.cpu.mem_write(helper, bytes.fromhex("4e800020"))
            machine.cpu.ctl_flush_tb()

        def record(cpu, address, size, user_data, output=traces[machine_index]):
            if address == 0x800B41FC:
                output.append(("angle", tuple(cpu.reg_read(UC_PPC_REG_FPR1 + i)
                                                for i in range(4))))
            elif address == 0x800B44EC:
                color_ptr = cpu.reg_read(UC_PPC_REG_5)
                output.append(("flat", (cpu.reg_read(UC_PPC_REG_3),
                                         cpu.reg_read(UC_PPC_REG_4),
                                         bytes(cpu.mem_read(color_ptr, 16)).hex(),
                                         *(cpu.reg_read(UC_PPC_REG_FPR1 + i)
                                           for i in range(4)))))
            elif address == 0x800B42EC:
                data_ptr = cpu.reg_read(UC_PPC_REG_3)
                output.append(("alarm", (cpu.reg_read(UC_PPC_REG_4),
                                          bytes(cpu.mem_read(data_ptr, 14)).hex(),
                                          *(cpu.reg_read(UC_PPC_REG_FPR1 + i)
                                            for i in range(4)))))
            elif address == 0x800B6C24:
                string_ptr = cpu.reg_read(UC_PPC_REG_4)
                output.append(("shader_lookup", (cpu.reg_read(UC_PPC_REG_3),
                                                   bytes(cpu.mem_read(string_ptr, 4)).decode("ascii"))))

        machine.cpu.hook_add(UC_HOOK_CODE, record)

    for machine in machines:
        machine.call_ext("func_80060C4C", HUD, 0)

    expected = [("angle", None), ("flat", None), ("angle", None)]
    if traces[0] != traces[1]:
        raise AssertionError(f"marker-only HUD call arguments differ: {traces}")
    if [kind for kind, _ in traces[0]] != [kind for kind, _ in expected]:
        raise AssertionError(f"fixture did not stay on the marker-only path: {traces[0]}")
    marker_only_trace = list(traces[0])

    # Exercise the visible ALRM branch as well. It should add a shader-data
    # render between the animated marker and the final angle reset.
    for machine in machines:
        machine.cpu.mem_write(GLOB + 0x520 + 0x87BC + 0x18,
                              struct.pack(">f", 50.0))
    for trace in traces:
        trace.clear()
    for machine in machines:
        machine.call_ext("func_80060C4C", HUD, 0)
    if traces[0] != traces[1]:
        raise AssertionError(f"ALRM HUD call arguments differ: {traces}")
    expected_alarm = ["angle", "flat", "shader_lookup", "angle", "alarm", "angle"]
    if [kind for kind, _ in traces[0]] != expected_alarm:
        raise AssertionError(f"fixture did not take the ALRM path: {traces[0]}")
    alarm_trace = list(traces[0])

    # Exercise repeated icon selection, position stepping, and shading over
    # several frame modes and counts. Give each texture slot a unique value so
    # the trace identifies the exact table entry selected by the game.
    loop_cases = []
    for mode in (0, 3, 6, 9, 12, 15):
        for count in (1, 2, 3, 6):
            for machine in machines:
                cpu = machine.cpu
                cpu.mem_write(GLOB + 0x520 + 0x87BC + 0x18,
                              struct.pack(">f", 100.0))
                cpu.mem_write(HUD + 0x2C, bytes([mode]))
                cpu.mem_write(GLOB + 0x2C0, bytes([count]))
                for slot in range(4):
                    cpu.mem_write(HUD + 0x6D0 + slot * 4,
                                  struct.pack(">I", 0x81710000 + slot * 0x100))
            for trace in traces:
                trace.clear()
            for machine in machines:
                machine.call_ext("func_80060C4C", HUD, 0)
            if traces[0] != traces[1]:
                raise AssertionError(
                    f"icon-loop HUD arguments differ for mode={mode}, count={count}: {traces}")
            kinds = [kind for kind, _ in traces[0]]
            if kinds.count("flat") != count + 1 or kinds[:3] != ["angle", "flat", "angle"]:
                raise AssertionError(
                    f"fixture did not draw {count} repeated icons for mode={mode}: {traces[0]}")
            loop_cases.append({"mode": mode, "count": count,
                               "trace": list(traces[0])})

    # Exercise interactions that affect the first marker and the Berserk bar:
    # HUD layout index, player index, character palette/texture, slot, angle,
    # alarm active flag/value/countdown, and mode boundary. The renderer/helper
    # trace is the observable output of this routine; its only other writes are
    # its private stack frame.
    matrix = []
    alarm_inputs = [
        (0, 100.0, 0),       # inactive, terminal
        (0, 50.0, 0),         # inactive progress display
        (1, 100.0, 0),        # active, zero frames
        (1, 50.0, 225),       # active countdown
        (1, 0.0, 450),        # full timer
        (0, 99.5, 0),         # near-terminal inactive timer
        (1, 1.0, -1),         # signed frame edge
        (1, 100.0, 900),      # maximum nominal countdown
    ]
    for case_index in range(256):
        idx = case_index % 4
        pidx = (case_index // 2) % 4
        char = (case_index * 3) % 8
        variant = (case_index * 5) % 16
        slot = case_index % 4
        count = (0, 1, 2, 6)[case_index % 4]
        mode = case_index
        angle = (-180.0, -45.0, 0.0, 71.5, 180.0, 359.0)[case_index % 6]
        active, value, remaining = alarm_inputs[case_index % len(alarm_inputs)]
        fps = 60
        player = GLOB + 0x520 + pidx * 0xB400
        for machine in machines:
            cpu = machine.cpu
            cpu.mem_write(0x8010C960, struct.pack(">I", fps))
            cpu.mem_write(0x801A5C98, bytes([idx]))
            cpu.mem_write(HUD, bytes(0x1100))
            cpu.mem_write(HUD + 0x2C, bytes([mode]))
            cpu.mem_write(HUD + 0x664 + pidx * 0x14,
                          struct.pack(">f", angle))
            cpu.mem_write(HUD + 0x6AC + (variant + 0x15) * 4,
                          struct.pack(">I", 0x81720000 + case_index * 4))
            cpu.mem_write(HUD + 0x98C + (char + 3) * 4,
                          struct.pack(">I", 0x20 + char))
            for texture_slot in range(4):
                cpu.mem_write(HUD + 0x6D0 + texture_slot * 4,
                              struct.pack(">I", 0x81730000 + texture_slot * 0x100))
            cpu.mem_write(player + 0xB385, bytes([char]))
            cpu.mem_write(player + 0xB386, bytes([variant]))
            cpu.mem_write(player + 0xB380, bytes([slot]))
            cpu.mem_write(GLOB + 0x2C0 + slot, bytes([count]))
            timer = player + 0x87BC
            cpu.mem_write(timer + 0x18, struct.pack(">f", value))
            cpu.mem_write(timer + 0x1C, struct.pack(">I", active))
            cpu.mem_write(timer + 0x20, struct.pack(">h", remaining))
        for trace in traces:
            trace.clear()
        for machine in machines:
            saved_fprs = [machine.cpu.reg_read(UC_PPC_REG_FPR1 + i)
                          for i in range(13, 31)]
            machine.call_ext("func_80060C4C", HUD, pidx)
            if machine.cpu.reg_read(UC_PPC_REG_1) != STACK:
                raise AssertionError(f"stack pointer was not restored in case {case_index}")
            if [machine.cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)] != [0] * 18:
                raise AssertionError(f"callee-saved GPRs changed in case {case_index}")
            if [machine.cpu.reg_read(UC_PPC_REG_FPR1 + i) for i in range(13, 31)] != saved_fprs:
                raise AssertionError(f"callee-saved FPRs changed in case {case_index}")
        if traces[0] != traces[1]:
            raise AssertionError(
                f"HUD state matrix differs for case {case_index}: "
                f"idx={idx}, pidx={pidx}, char={char}, variant={variant}, "
                f"slot={slot}, mode={mode:#x}, active={active}, value={value}, "
                f"remaining={remaining}, count={count}, "
                f"fps={[bytes(m.cpu.mem_read(0x8010C960, 4)).hex() for m in machines]}, "
                f"timer={[bytes(m.cpu.mem_read(player + 0x87BC, 0x24)).hex() for m in machines]}: {traces}")
        visible_alarm = (active != 0 or value != 100.0 or mode > 0x11)
        kinds = [kind for kind, _ in traces[0]]
        expected_flats = 1 + count
        expected_alarms = int(visible_alarm)
        if kinds.count("flat") != expected_flats or kinds.count("alarm") != expected_alarms:
            raise AssertionError(
                f"unexpected render path in state case {case_index}: {traces[0]}")
        matrix.append({"case": case_index, "idx": idx, "pidx": pidx,
                       "char": char, "variant": variant, "slot": slot,
                       "mode": mode, "alarm_active": active,
                       "alarm_value": value, "remaining_frames": remaining,
                       "count": count, "frames_per_second": fps})

    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "source_sha256": {
            "baserom.dol": sha256(dol_path),
            "research/player_candidates.cpp": sha256(ROOT / "research/player_candidates.cpp"),
            "research/player.ld": sha256(ROOT / "research/player.ld"),
            "tools/verify_hud_render.py": sha256(Path(__file__)),
            "tools/build_player_verification.py": sha256(ROOT / "tools/build_player_verification.py"),
            "tools/verify_player.py": sha256(ROOT / "tools/verify_player.py"),
            "tools/ppc_harness.py": sha256(ROOT / "tools/ppc_harness.py"),
            "tools/dol.py": sha256(ROOT / "tools/dol.py"),
        },
        "elf_path": "build/research/player_candidates.elf",
        "elf_sha256": sha256(elf),
        "per_function": {"func_80060C4C": 1},
        "per_function_addresses": {"func_80060C4C": ADDRESS},
        "traces": {"marker_only": marker_only_trace, "alarm": alarm_trace,
                   "icon_loop": loop_cases, "state_matrix": matrix},
        "cases": 282,
        "coverage": {
            "mode_byte_values": 256,
            "layout_indices": 4,
            "player_indices": 4,
            "player_slots": 4,
            "character_palette_indices": 8,
            "marker_texture_variants": 16,
            "repeated_icon_counts": [0, 1, 2, 3, 6],
            "alarm_active_states": [0, 1],
            "runtime_hz": 60,
            "alarm_timing_cases": 8,
        },
        "comparison": "Exact DOL-versus-candidate traces for marker texture/color/quad, angle calls, BERF shader lookup, alarm shader payload and geometry, repeated-icon texture/color/quad, plus stack pointer and callee-saved GPR/FPR preservation.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "traces": report["traces"],
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
