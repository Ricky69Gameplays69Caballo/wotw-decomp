"""Verify the no-target state reset and range gates inside func_8004AFAC."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_25,
    UC_PPC_REG_31, UC_PPC_REG_CR, UC_PPC_REG_FPR30, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func8004AFACNoTargetStatePath"
START = 0x8004BACC
ROUTES = (0x8004BCBC, 0x8004C418)
SELF, OWNER, INPUT, CANDIDATE_FRAME = 0x81330000, 0x81400000, 0x81E00000, 0x81D00000
FRAME = STACK - 0x90
FPS_GLOBAL = 0x800FC960
REPORT = ROOT / "build/research/player-combat-no-target-state-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def f32_bits(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]


def f32_as_fpr(value):
    return struct.unpack(">Q", struct.pack(">d", struct.unpack(">f", struct.pack(">f", value))[0]))[0]


def setup(machine, case, rng, candidate=False):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    instance = bytearray(rng.getrandbits(8) for _ in range(0x400))
    struct.pack_into(">I", instance, 0x64, OWNER)
    cpu.mem_write(SELF, bytes(instance))
    owner = bytearray(rng.getrandbits(8) for _ in range(0x8800))
    category, range_base, cr4_equal, fps, distance, attack_range, timer, owner_state = case
    owner[0x87AE] = owner_state
    cpu.mem_write(OWNER, bytes(owner))
    stack_frame = bytearray(rng.getrandbits(8) for _ in range(0x100))
    frame_address = CANDIDATE_FRAME if candidate else FRAME
    cpu.mem_write(frame_address, bytes(stack_frame))
    cpu.mem_write(SELF + 0x8C, struct.pack(">f", distance))
    cpu.mem_write(SELF + 0x34, struct.pack(">f", attack_range))
    cpu.mem_write(SELF + 0x10, struct.pack(">f", timer))
    cpu.mem_write(FPS_GLOBAL, struct.pack(">I", fps & 0xFFFFFFFF))
    packed_input = struct.pack(">IifII", SELF, category, range_base, cr4_equal, frame_address)
    cpu.mem_write(INPUT, packed_input)
    cpu.reg_write(UC_PPC_REG_1, FRAME)
    cpu.reg_write(UC_PPC_REG_25, category & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_CR, 0x2000 if cr4_equal else 0)
    cpu.reg_write(UC_PPC_REG_FPR30, f32_as_fpr(range_base))
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "player_combat_no_target_state_path")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    captured = {"route": None}

    def stop_at_route(cpu, address, size, data):
        if address in ROUTES:
            captured["route"] = address
            cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop_at_route)
    rng = random.Random(0xBACC)
    cases = []
    for category in range(256):
        cases.append((category, 0.5, 0, 60, 0.25, 100.0, -1.0, 0x63))
    for owner_state in range(256):
        cases.append((0x16, 0.5, 0, 60, 0.25, 100.0, -1.0, owner_state))
    for category in (0x16, 0x15):
        offset = struct.unpack(">f", dol.read(0x800F4B0C if category == 0x16 else 0x800F4B08, 4))[0]
        for fps in (0, 1, 29, 30, 60, 255, 0xFFFFFFFF):
            target = struct.unpack(">f", struct.pack(">f", 0.5 + offset))[0]
            attack = float((fps * 3) & 0xFFFFFFFF)
            for distance in (target - 0.001, target, target + 0.001):
                for attack_range in (attack - 0.5, attack, attack + 0.5):
                    for cr4 in (0, 1):
                        sentinel = struct.unpack(">f", dol.read(0x800F4AE8, 4))[0]
                        cases.append((category, 0.5, cr4, fps, distance, attack_range,
                                      sentinel, 0x63))
    for _ in range(2048):
        category = rng.randrange(256)
        fps = rng.choice((0, 1, 30, 60, 255, 0xFFFFFFFF, rng.getrandbits(32)))
        cases.append((category, rng.uniform(-20, 20), rng.randrange(2), fps,
            rng.uniform(-100, 100), rng.uniform(-100, 100), rng.choice((-1.0, 0.0, 1.0)),
            rng.choice((0x63, 0x63, rng.randrange(256)))))

    for index, case in enumerate(cases):
        setup(original, case, random.Random(0xBACC0000 + index))
        captured["route"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=256)
        expected_route = captured["route"]
        if expected_route is None:
            raise AssertionError({"case": index, "reason": "DOL path reached no expected exit",
                                  "pc": hex(original.cpu.reg_read(UC_PPC_REG_PC))})
        expected_self = bytes(original.cpu.mem_read(SELF, 0x400))
        expected_frame = bytes(original.cpu.mem_read(FRAME, 0x100))

        setup(candidate, case, random.Random(0xBACC0000 + index), candidate=True)
        actual_route = candidate.call(NAME, INPUT, instruction_budget=256)
        actual_self = bytes(candidate.cpu.mem_read(SELF, 0x400))
        actual_frame = bytes(candidate.cpu.mem_read(CANDIDATE_FRAME, 0x100))
        expected_flag = expected_frame[0x84:0x88]
        actual_flag = actual_frame[0x84:0x88]
        if (actual_route, actual_self, actual_flag) != (expected_route, expected_self, expected_flag):
            raise AssertionError({"case": index, "input": case,
                "expected_route": hex(expected_route), "actual_route": hex(actual_route),
                "self_diffs": [i for i, (a, b) in enumerate(zip(expected_self, actual_self)) if a != b][:24],
                "expected_frame_flag": expected_flag.hex(), "actual_frame_flag": actual_flag.hex()})

    source = ROOT / "research/player_combat_no_target_state_path.cpp"
    linker_script = ROOT / "research/player_combat_no_target_state_path.ld"
    report = {"status": "passed", "name": NAME, "address": START,
        "cases": len(cases), "dol_sha1": dol.sha1, "routes": [hex(x) for x in ROUTES],
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: START},
        "dependencies": [],
        "scope": "Covers func_8004AFAC's no-target actor-state classification and category-0x63 reset/range logic from 0x8004BACC to the BCBC shared reset or C418 exit. For non-0x63 actor state the DOL passes through BDBC with r16=1, which immediately routes to C418. Tests all actor-state and category bytes, range/FPS boundaries, CR4 equality gates, sentinel timer behavior and randomized inputs. Compares the complete affected instance, the frame output word, and exact terminal route; DOL-only stack conversion temporaries are excluded. Downstream shared reset/selector logic is reported separately.",
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/player_combat_no_target_state_path.cpp": sha(source),
            "research/player_combat_no_target_state_path.ld": sha(linker_script),
            "tools/verify_player_combat_no_target_state.py": sha(Path(__file__))},
        "elf_path": "build/research/player_combat_no_target_state_path.elf", "elf_sha256": sha(elf),
        "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL player-combat no-target-state comparisons")


if __name__ == "__main__":
    main()
