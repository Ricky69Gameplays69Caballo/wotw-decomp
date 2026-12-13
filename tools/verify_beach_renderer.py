"""Differentially check Beach renderer control flow with paired backend doubles."""
import hashlib, json, struct
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, compile_cpp, begin_report, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_PC

NAME = "func_80069318"
ADDR = 0x80069318
SELF = 0x80150000
GAME = 0x80160000
GEOMETRIES = 0x80170000
SCALE = 0x80180000
MATRIX_TABLE = 0x801A5D80
REPORT = ROOT / "build/research/beach-renderer-verification.json"
HOOKS = {
    0x80068190: (1, 0),       # event preparation
    0x80068E7C: (1, 0),       # state-4 camera/event update
    0x80068F14: (1, 0),       # state-0 token installation
    0x800B8B68: (2, 0),       # render-list submission
    0x80003A0C: (2, 0),       # face matrix
    0x800B0914: (4, 0),       # frame constructor
    0x800AF534: (2, 0),       # frame interpolation
    0x800B08EC: (4, 0),       # joint construction
    0x80003918: (3, 0),       # vector transform
    0x800B0B48: (0, 4),       # scene matrix helper
    0x800B0B90: (1, 6),       # directional light
    0x800B0BDC: (3, 0),       # skinned character submit
}

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def norm(value, sp):
    if STACK - 0x10000 <= value < STACK + 0x100:
        return "stack"
    return value

def main():
    begin_report(REPORT)
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "beach_event_candidates")
    funcs = {NAME: (ADDR, None)}
    original = PowerPCMachine(dol, funcs)
    candidate = PowerPCMachine(dol, funcs, elf=elf)
    logs = {original: [], candidate: []}
    for machine in (original, candidate):
        def hook(cpu, address, size, user_data, log=logs[machine]):
            sp = cpu.reg_read(UC_PPC_REG_1)
            gpr_count, fpr_count = HOOKS[address]
            gprs = tuple(norm(cpu.reg_read(UC_PPC_REG_3 + i), sp) for i in range(gpr_count))
            fprs = tuple(cpu.reg_read(UC_PPC_REG_FPR1 + i) for i in range(fpr_count))
            log.append((address, gprs, fprs))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        for address in HOOKS:
            machine.cpu.hook_add(UC_HOOK_CODE, hook, begin=address, end=address)

    status_pairs = ((0, 0), (1, 1), (3, 3), (2, 2),
                    (1, 2), (2, 1), (1, 3), (3, 1),
                    (0, 1), (1, 0), (0, 2), (2, 0),
                    (0, 3), (3, 0), (2, 3), (3, 2))
    # Every event-state byte is covered with no character rendering. Then test
    # all status-class combinations in each branch-bearing event state and
    # sweep every possible status byte independently on both player slots.
    scenarios = [(state, (state * 41 + state // 7) & 0xFF or 1, (0, 0))
                 for state in range(256)]
    scenarios += [(state, 72 if state == 3 else 1, pair)
                  for state in (0, 1, 2, 3, 4, 5, 6, 255)
                  for pair in status_pairs[1:]]
    scenarios += [(2, (value * 13 + 1) & 0xFF, (value, 2))
                  for value in range(256)]
    scenarios += [(2, (value * 17 + 1) & 0xFF, (2, value))
                  for value in range(256)]
    # State 0 at frame zero requests token installation; intercept and log
    # the separate helper while exercising this caller branch.
    scenarios += [(0, 0, pair) for pair in status_pairs]
    cases = []
    geometry_size = 8 * 0x9C
    for scenario_index, (state, frame, pair) in enumerate(scenarios):
        for machine in (original, candidate):
            machine.cpu.mem_write(0x801A5B44, struct.pack(">I", GAME))
            game = bytearray(0x400)
            struct.pack_into(">I", game, 0x1E8, GEOMETRIES)
            machine.cpu.mem_write(GAME, bytes(game))
            machine.cpu.mem_write(GEOMETRIES, bytes(
                ((scenario_index * 29 + offset * 17 + 11) & 0xFF)
                for offset in range(geometry_size)))
            scale = bytearray(0x40)
            struct.pack_into(">f", scale, 0x2C,
                             (0.5, 1.0, 1.75, 2.5)[scenario_index % 4])
            machine.cpu.mem_write(SCALE, bytes(scale))
            machine.cpu.mem_write(MATRIX_TABLE, bytes(
                (scenario_index + offset * 7) & 0xFF for offset in range(0x100)))
            obj = bytearray(0x4700)
            obj[0x4668] = state
            struct.pack_into(">I", obj, 0x3F28, frame)
            obj[0x3F20], obj[0x3F21] = scenario_index % 8, (scenario_index + 3) % 8
            obj[0x4660:0x4663] = bytes(((scenario_index + i + 5) % 8 for i in range(3)))
            obj[0x2720] = scenario_index % 4
            for slot, status in enumerate(pair):
                player = slot * 0xBFC
                obj[player + 0x3280] = status
                obj[player + 0x2720] = (slot + 1) & 0xFF
                for off, val in ((0x3264, 12.5 + slot), (0x326C, -3.25 - slot),
                                 (0x3270, 1.0 + slot), (0x3274, 2.0 + slot),
                                 (0x3278, -4.0 - slot), (0x3284, 5.5 + slot)):
                    struct.pack_into(">f", obj, player + off, val)
                character = player + 0x2728
                for off in (0xB48, 0xB60, 0xB70):
                    if off == 0xB60:
                        struct.pack_into(">I", obj, character + off, SCALE)
                    else:
                        struct.pack_into(">I", obj, character + off, 0x3F000000 + off + slot)
                for off in range(0xB60, 0xB9C, 4):
                    if off not in (0, 0xB60):
                        struct.pack_into(">f", obj, character + off, 0.5 + (off & 0xF) / 16.0)
            machine.cpu.mem_write(SELF, bytes(obj))
        logs[original].clear(); logs[candidate].clear()
        original.call(NAME, SELF)
        candidate.call(NAME, SELF)
        if logs[original] != logs[candidate]:
            raise AssertionError({"state": state, "statuses": pair, "original_calls": logs[original], "candidate_calls": logs[candidate]})
        if original.cpu.reg_read(UC_PPC_REG_1) != STACK or candidate.cpu.reg_read(UC_PPC_REG_1) != STACK:
            raise AssertionError("stack pointer not restored")
        for address, size, label in ((SELF, 0x4700, "event object"),
                                     (GAME, 0x400, "game fixture"),
                                     (GEOMETRIES, geometry_size, "geometry array"),
                                     (MATRIX_TABLE, 0x100, "renderer matrix table")):
            old = bytes(original.cpu.mem_read(address, size))
            new = bytes(candidate.cpu.mem_read(address, size))
            if old != new:
                offset = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
                raise AssertionError({"state": state, "statuses": pair, "area": label, "offset": hex(offset), "old": old[offset], "new": new[offset]})
        cases.append({"state": state, "frame": frame, "player_statuses": pair, "calls": len(logs[original])})
    tracked = ["research/beach_event_candidates.cpp", "asm/SpecialEvents/SE_Beach.s",
               "tools/verify_beach_renderer.py", "research/beach_event_candidates.ld",
               "tools/ppc_harness.py", "tools/dol.py", "tools/local/research-config.json"]
    report = {
        "status": "passed", "address": ADDR, "dol_sha1": dol.sha1,
        "scope": f"{len(cases)} DOL/C comparisons cover every byte value of the event state and each player's status, all 16 representative status-class pairs in branch-bearing states, and the state-0 frame-zero token-installation call. The full event object, render geometry, game fixture, global matrix table, dependency call order/arguments and stack are compared. Render-list, camera/event, token, face-matrix, character animation, joint, transform, lighting and skinned-submit backends are bypassed identically and logged; this verifies renderer orchestration and state mutations, not GX hardware/backend behavior.",
        "dependency_doubles": {hex(address): "logged and returned identically" for address in HOOKS},
        "source_sha256": {"baserom.dol": sha(dol_path), **{path: sha(ROOT / path) for path in tracked}},
        "elf_path": "build/research/beach_event_candidates.elf", "elf_sha256": sha(elf),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDR},
        "event_state_values_exhausted": list(range(256)),
        "player_status_values_exhausted_per_slot": list(range(256)),
        "captured_dependencies": [f"0x{address:08X}" for address in HOOKS],
        "cases": cases
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT)}, indent=2))

if __name__ == "__main__": main()


