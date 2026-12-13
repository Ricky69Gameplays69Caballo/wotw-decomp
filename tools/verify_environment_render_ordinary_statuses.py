"""Compare inactive-slot renderer dispatch and lighting setup to the DOL."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn import UcError
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

ENV = 0x81200000
ENV_SIZE = 0x60000
GAME = 0x81100000
LIGHT = 0x81140000
SET_LIGHT = 0x800B5D58
CLIP_ADD = 0x800B8B68
EVENT = 0x81310000
BANK = 0x81320000
MATCH = 0x81180000
REPORT = ROOT / "build/research/environment-render-paths-verification.json"
SYMBOL = "RenderObjectsVerifiedPaths"
FUNCTIONS = {SYMBOL: (0x80033568, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def invoke(machine):
    cpu = machine.cpu
    for register in range(32):
        cpu.reg_write(UC_PPC_REG_0 + register, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_0 + 13, 0x802613A0)
    cpu.reg_write(UC_PPC_REG_3, ENV)
    try:
        cpu.emu_start(machine.symbols[SYMBOL], STOP, count=200000)
    except UcError as error:
        raise AssertionError(f"DOL run failed at {cpu.reg_read(UC_PPC_REG_PC):#x}: {error}") from error
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{SYMBOL} did not return at {cpu.reg_read(UC_PPC_REG_PC):#x}")


def run():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified", "reason": "run in progress"}, indent=2) + "\n", encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "environment_render_paths")
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    machines = (original, candidate)
    calls = {machine: [] for machine in machines}
    for machine in machines:
        def set_light(cpu, address, size, user_data, target=machine):
            calls[target].append(cpu.reg_read(UC_PPC_REG_3))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, set_light, begin=SET_LIGHT, end=SET_LIGHT)
        def resolve_geometry(cpu, address, size, user_data, target=machine):
            name = bytes(cpu.mem_read(cpu.reg_read(UC_PPC_REG_4), 4))
            ids = {b"PS04": 0, b"PP04": 1, b"PH03": 2, b"PHT3": 3,
                   b"PH00": 4, b"PP00": 5, b"HS04": 6, b"PH04": 7}
            geometry_id = ids[name]
            calls[target].append(("resolve", cpu.reg_read(UC_PPC_REG_3), name, geometry_id))
            cpu.reg_write(UC_PPC_REG_3, geometry_id)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, resolve_geometry,
                             begin=0x800B6CC8, end=0x800B6CC8)
        def clip_add(cpu, address, size, user_data, target=machine):
            calls[target].append(("clip", cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, clip_add, begin=CLIP_ADD, end=CLIP_ADD)

    rng = random.Random(0x33568)
    allowed = (0, 12, 14, 15, 127, 255)
    cases = []
    active_statuses = (1, 2, 3, 4, 5, 6, 7, 9, 11)
    event_pairs = ((11, 7, b"PS04", b"PP04"), (9, 9, b"PH03", b"PHT3"),
                   (7, 0, b"PH00", b"PP00"), (5, 6, b"HS04", b"PH04"))
    for case_index in range(450):
        state = bytearray(rng.randrange(256) for _ in range(ENV_SIZE))
        statuses = [rng.choice(allowed) for _ in range(50)]
        active_slot = case_index % 50
        if case_index == 0:
            statuses = [0] * 50
        elif case_index == 1:
            statuses = [12] * 50
        active_status = active_statuses[case_index // 50]
        statuses[active_slot] = active_status
        for slot, status in enumerate(statuses):
            state[0x22AC + slot * 0x1BB0 + 0x1BA4] = status
        active_object = 0x22AC + active_slot * 0x1BB0
        struct.pack_into(">I", state, active_object + 0x750, 0x81300000)
        struct.pack_into(">I", state, active_object + 0x7EC, 0x81300000)
        struct.pack_into(">I", state, active_object + 0x1B94, EVENT)
        state[active_object + 0x1BA5] = active_slot % 4
        struct.pack_into(">I", state, active_object + 0x1BA7, 0)
        struct.pack_into(">I", state, active_object + 0x1058 + 0xC8, 0)
        struct.pack_into(">B", state, active_object + 0x1BAC, rng.randrange(256))
        animation_phase = (0, 1, 19, 20, 39, 40, 41, 49, 50, 79, 99, 100, 179, 200, 239, 255)[case_index % 16]
        state[active_object + 0x1BAD] = animation_phase
        for offset in (0x1B6C, 0x1B70, 0x1B74, 0x1B78, 0x1B7C, 0x1B80):
            struct.pack_into(">f", state, active_object + offset, rng.uniform(-5.0, 5.0))
        for offset in range(0x1018, 0x1064, 4):
            struct.pack_into(">f", state, active_object + offset, rng.uniform(-2.0, 2.0))
        model = bytearray(0x80)
        struct.pack_into(">I", model, 0x20, 0)
        struct.pack_into(">f", model, 0x2C, rng.uniform(0.1, 3.0))
        bank = bytearray(8 * 0x9C)
        for geometry_id in range(8):
            record = geometry_id * 0x9C
            struct.pack_into(">I", bank, record, 0x81300000)
            for byte in range(4, 0x9C):
                bank[record + byte] = (geometry_id * 19 + byte * 7 + case_index) & 0xFF
        event_data = bytearray(0x100)
        event_data[0x7B] = 6 if case_index % 4 == 1 else 0
        event_name = None
        event_id = None
        player_selector = active_slot % 4
        player_flag = 0
        mode = 0
        if active_status == 5:
            mode, wanted_event, first_name, second_name = event_pairs[active_slot % 4]
            event_match = active_slot % 5 != 0
            event_data[0x85] = wanted_event if event_match else (wanted_event + 1) & 0xFF
            if active_status == 5 and active_slot % 2:
                struct.pack_into(">I", event_data, 4, 1)
            player_flag = 1 if (active_slot + case_index) % 2 else 0
            if event_match:
                event_name = first_name if player_flag else second_name
                event_id = {b"PS04": 0, b"PP04": 1, b"PH03": 2, b"PHT3": 3,
                            b"PH00": 4, b"PP00": 5, b"HS04": 6, b"PH04": 7}[event_name]
        for machine in machines:
            cpu = machine.cpu
            cpu.mem_write(ENV, bytes(state))
            cpu.mem_write(0x81300000, bytes(model))
            cpu.mem_write(EVENT, bytes(event_data))
            cpu.mem_write(BANK, bytes(bank))
            cpu.mem_write(0x801A5B44, struct.pack(">I", GAME))
            cpu.mem_write(GAME + 0x2D87C, struct.pack(">I", LIGHT))
            cpu.mem_write(GAME + 0x518, struct.pack(">I", MATCH))
            cpu.mem_write(MATCH + 0x5BD, bytes((mode,)))
            cpu.mem_write(GAME + player_selector * 0xB400 + 0x8CC8,
                          struct.pack(">I", player_flag))
            cpu.mem_write(ENV + 0x20F0, struct.pack(">I", BANK))
            calls[machine].clear()
        invoke(original)
        invoke(candidate)
        selected_geometry_offset = (0x7EC if active_status == 5 and
                                    struct.unpack_from(">I", event_data, 4)[0] != 0 else 0x750)
        expected_calls = [LIGHT + 0x212C]
        if event_name is not None:
            expected_calls.append(("resolve", ENV + 0x20E8, event_name, event_id))
        expected_calls.extend((("clip", ENV + 0x20E8,
                                ENV + active_object + selected_geometry_offset), 0))
        if calls[original] != expected_calls or calls[candidate] != expected_calls:
            raise AssertionError({"case": case_index, "original": calls[original],
                                  "candidate": calls[candidate], "expected": expected_calls,
                                  "seeded_status": state[active_object + 0x1BA4]})
        first = bytes(original.cpu.mem_read(ENV, ENV_SIZE))
        second = bytes(candidate.cpu.mem_read(ENV, ENV_SIZE))
        if first != second:
            mismatch = next((i for i, (a, b) in enumerate(zip(first, second)) if a != b), None)
            raise AssertionError({"case": case_index, "error": "environment state mismatch",
                                  "offset": hex(mismatch) if mismatch is not None else "candidate changed",
                                  "original": first[mismatch] if mismatch is not None else None,
                                  "candidate": second[mismatch] if mismatch is not None else None,
                                  "original_word": first[mismatch & ~3:(mismatch & ~3) + 4].hex() if mismatch is not None else None,
                                  "candidate_word": second[mismatch & ~3:(mismatch & ~3) + 4].hex() if mismatch is not None else None,
                                  "slot": active_slot, "active_status": active_status,
                                  "calls": calls[original], "candidate_calls": calls[candidate]})
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_1) != STACK:
                raise AssertionError({"case": case_index, "error": "stack mismatch"})
        cases.append({"case": case_index, "statuses": statuses})

    source_paths = ["research/environment_render_paths.cpp", "research/environment_render_paths.ld",
                    "tools/verify_environment_render_ordinary_statuses.py", "tools/ppc_harness.py",
                    "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "candidate_symbol": candidate.symbols[SYMBOL],
              "original_entry": 0x80033568, "cases": len(cases), "path_only": True,
              "function_inventory_credit": False, "byte_coverage_credit": 0,
              "scope": "Checks ordinary statuses 1/2/3/4/6/7/9/11 and the status-5 event-geometry path at all 50 slot positions (450 cases). Event fixtures exercise all four mode/event pairs, both geometry-name selector results, nonmatching pairs, and status-5 alternate geometry. Status-2 curves, status-9 fades, event-type-6 secondary scale, and near-zero clamp are included. Status-6 shadow executes the original DOL routine with +0xC8 zero. Matrix helpers execute from the DOL; geometry resolver, lighting, and render-list calls are paired hooks. Compares call order/arguments, full environment memory, and stack. Counted subobject paths remain outside scope.",
              "source_sha256": {path: sha(ROOT / path) for path in source_paths},
              "elf_path": "build/research/environment_render_paths.elf",
              "elf_sha256": sha(elf), "cases_detail": cases}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    run()
