"""Compare the recovered OSD marker-rendering routine against retail execution."""
import hashlib
import json
import struct
from pathlib import Path
from dol import Dol
from build_player_verification import build_player_verification
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_FPR1)

NAME, ADDRESS = "func_80060C4C", 0x80060C4C
GLOB, OSD = 0x815E0000, 0x816C0000
ANGLE, RENDER = 0x800B41FC, 0x800B44EC
SHADER, ALARM_DRAW = 0x800B6C24, 0x800B42EC

def initialize(machine, alarm_value=100.0, alarm_active=0, remaining_frames=30,
               marker_count=0, mode=0, p_idx=0, player_slot=0, char_id=0,
               marker_variant=0, hud_index=0, angle=0.0):
    cpu = machine.cpu
    cpu.mem_write(0x801A5B44, GLOB.to_bytes(4, "big"))
    cpu.mem_write(0x801A5C98, bytes((hud_index & 0xFF,)))
    cpu.mem_write(GLOB, bytes(0x400))
    cpu.mem_write(OSD, bytes(0x1000))
    # Character id / marker variant / alarm state / marker-row count.
    player = GLOB + p_idx * 0xB400 + 0x520
    cpu.mem_write(player + 0xB385, bytes((char_id & 0xFF, marker_variant & 0xFF)))
    cpu.mem_write(player + 0x87D4, struct.pack(">f", alarm_value))
    cpu.mem_write(player + 0x87D8, alarm_active.to_bytes(4, "big"))
    cpu.mem_write(player + 0x87DC, struct.pack(">h", remaining_frames))
    cpu.mem_write(player + 0xB380, bytes((player_slot & 0xFF,)))
    cpu.mem_write(GLOB + 0x2C0 + (player_slot & 0xFF), bytes((marker_count & 0xFF,)))
    cpu.mem_write(0x8010C960, (60).to_bytes(4, "big"))
    # Distinct layout values make coordinate/size ordering errors visible.
    for row_index in range(8):
        row = [12.0 + row_index, 18.0 + 2 * row_index,
               27.0 + row_index, 31.0 + row_index, 2.0, 3.0, 4.0,
               5.0, 6.0, 7.0, 8.0, 9.0]
        cpu.mem_write(0x80182E50 + row_index * 0xA8,
                      struct.pack(">12f", *row))
    cpu.mem_write(0x80182F58, struct.pack(">f", 0.25))
    cpu.mem_write(0x80182F5C, struct.pack(">f", 1.5))
    cpu.mem_write(0x80182F60, struct.pack(">f", 0.5))
    cpu.mem_write(OSD + 0x664 + p_idx * 0x14, struct.pack(">f", angle))
    cpu.mem_write(OSD + 0x2C, bytes([mode & 0xFF]))
    cpu.mem_write(OSD + 0x998, struct.pack(">I", 0xFF))
    cpu.mem_write(OSD + 0x700, struct.pack(">I", 0x81700000))

def run(dol, elf, candidate, p_idx=0, **fixture):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    initialize(machine, p_idx=p_idx, **fixture)
    cpu = machine.cpu
    # The renderer state APIs are modeled as effect-capturing sinks. Their
    # inputs are retained and compared; hardware GX state is outside this test.
    cpu.mem_write(ANGLE, bytes.fromhex("4e800020"))
    cpu.mem_write(RENDER, bytes.fromhex("4e800020"))
    cpu.mem_write(SHADER, bytes.fromhex("386000014e800020"))
    cpu.mem_write(ALARM_DRAW, bytes.fromhex("4e800020"))
    trace = []
    def capture(uc, address, size, user):
        if address == ANGLE:
            trace.append(("angle", tuple(uc.reg_read(UC_PPC_REG_FPR1 + i) for i in range(4))))
        elif address == RENDER:
            color = uc.reg_read(UC_PPC_REG_5)
            trace.append(("render", uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4),
                          bytes(uc.mem_read(color, 16)),
                          tuple(uc.reg_read(UC_PPC_REG_FPR1 + i) for i in range(4))))
        elif address == SHADER:
            trace.append(("shader", uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4)))
        elif address == ALARM_DRAW:
            ptr = uc.reg_read(UC_PPC_REG_3)
            trace.append(("alarm_draw", bytes(uc.mem_read(ptr, 24)),
                          tuple(uc.reg_read(UC_PPC_REG_FPR1 + i) for i in range(4))))
    cpu.hook_add(UC_HOOK_CODE, capture)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, 0x802613A0)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, OSD)
    cpu.reg_write(UC_PPC_REG_4, p_idx)
    cpu.emu_start(machine.symbols[NAME], STOP, count=100000)
    return trace, cpu.reg_read(UC_PPC_REG_1), tuple(
        cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32))

def main():
    build_player_verification()
    elf = ROOT / "build/research/player_candidates.elf"
    dol = Dol(ROOT / "baserom.dol")
    fixtures = [{}, {"alarm_value": 50.0}, {"marker_count": 2},
                {"alarm_value": 0.0, "alarm_active": 1, "remaining_frames": 30, "mode": 0x12}]
    # Exercise the complete byte-sized marker animation mode, including every
    # frame/texture branch, over representative marker rows and counts.
    for mode in range(256):
        fixtures.append({"mode": mode, "marker_count": mode % 6,
                         "p_idx": (mode >> 2) & 3,
                         "player_slot": (mode >> 4) & 7,
                         "char_id": (mode >> 5) % 12,
                         "marker_variant": (mode >> 3) % 12,
                         "hud_index": (mode >> 1) & 7,
                         "angle": ((mode % 91) - 45) * 0.75})
    # Cover each alarm branch and boundary family for all player slots.
    for p_idx in range(4):
        for alarm_value, active, frames, mode in (
                (100.0, 0, 0, 0), (0.0, 0, 0, 0), (50.0, 0, 0, 0),
                (100.0, 1, 900, 0), (100.0, 1, 0, 0),
                (100.0, 1, -30, 0), (100.0, 0, 0, 0x12),
                (-25.0, 0, 0, 0x11), (125.0, 0, 0, 0xFF)):
            fixtures.append({"p_idx": p_idx, "player_slot": p_idx + 2,
                             "char_id": (p_idx * 3) % 12,
                             "marker_variant": (p_idx * 5) % 12,
                             "hud_index": (p_idx * 2) % 8,
                             "alarm_value": alarm_value,
                             "alarm_active": active,
                             "remaining_frames": frames,
                             "mode": mode, "marker_count": p_idx + 1,
                             "angle": (p_idx - 1.5) * 53.25})
    for fixture in fixtures:
        original, candidate = run(dol, elf, False, **fixture), run(dol, elf, True, **fixture)
        if original != candidate:
            print("Fixture:", fixture)
            print("DOL trace/state:", original)
            print("C trace/state:  ", candidate)
            raise SystemExit("OSD marker render trace mismatch")
        candidate_trace = candidate[0]
        expected_renders = 1 + fixture.get("marker_count", 0)
        if sum(1 for item in candidate_trace if item[0] == "render") != expected_renders:
            raise SystemExit(f"Unexpected marker render count: {candidate_trace}")
    tracked = ["research/player_candidates.cpp", "research/player.ld", "tools/verify_player.py",
               "tools/build_player_verification.py", "tools/verify_func_80060C4C.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "DOL/C traces for all cases covering every byte-sized mode, four player indices, multiple HUD rows, character/texture variants, marker counts, alarm active/progress/threshold cases, exact sink arguments, stack pointer and preserved GPRs; renderer/shader/alarm dependencies use matched capture sinks",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/player_candidates.elf",
        "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest(),
        "captured_calls_per_fixture": "compared to the DOL trace",
        "fixture_count": len(fixtures), "mode_values_exhausted": list(range(256)),
        "player_indices": [0, 1, 2, 3], "intercepted_services": [
            "PSR_SFX_SetInterfaceAngle", "PSR_SFX_RenderInterfaceFlat",
            "PSR_ReturnIndependentShaderFromID", "func_800B42EC"]}
    out = ROOT / "build/research/func-80060C4C-verification.json"
    out.write_text(json.dumps(report, indent=2) + "\n")
    print("PASS: original and C OSD marker rendering traces match")

if __name__ == "__main__":
    main()
