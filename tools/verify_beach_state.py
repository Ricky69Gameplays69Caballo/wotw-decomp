"""Partial differential evidence for ordinary Beach event state updates."""
import hashlib, json, struct
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, compile_cpp, begin_report, STACK
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_PC
from unicorn import UC_HOOK_CODE

NAME = "func_80068FA8"
ADDR = 0x80068FA8
SELF = 0x80150000
GAME = 0x80160000
AUDIO = 0x80170000
CAMERA = 0x80171000
ROSTER = 0x80172000
REPORT = ROOT / "build/research/beach-state-verification.json"

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main():
    begin_report(REPORT)
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {NAME: (ADDR, None)})
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "beach_event_candidates")
    candidate = PowerPCMachine(dol, {NAME: (ADDR, None)}, elf=elf)
    # The three shared per-frame effectors are outside this function's scope.
    # Intercept them identically to isolate the state machine and transition calls.
    shared_logs = {original: [], candidate: []}
    def bypass_shared_effector(cpu, address, size, user_data, logs=None):
        if logs is not None:
            logs.append((address, cpu.reg_read(UC_PPC_REG_3)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    for machine in (original, candidate):
        for address in (0x80068674, 0x80068A18, 0x80068CF4):
            machine.cpu.hook_add(
                UC_HOOK_CODE,
                lambda cpu, pc, size, user, logs=shared_logs[machine]:
                    bypass_shared_effector(cpu, pc, size, user, logs),
                begin=address, end=address)
    cases = []
    scenarios = [(0, 0, 0, 6, (2, 3)), (0, 0x162, 0, 6, (2, 3)),
                 (0, 0x165, 0, 6, (2, 3)), (0, 0, 1, 6, (2, 3)),
                 (1, 0, 0, 6, (2, 3)), (1, 1, 0, 6, (2, 3)),
                 (1, 0x167, 0, 6, (2, 3)), (3, 0, 0, 6, (2, 3)),
                 (3, 0x47, 0, 6, (2, 3)), (4, 0, 0, 6, (2, 3)),
                 (4, 0x167, 0, 6, (2, 3)), (5, 0, 0, 6, (2, 3)),
                 (5, 0xB3, 0, 6, (2, 3)), (6, 0, 0, 6, (2, 3))]
    scenarios += [(2, 0x77, 0, count, (count - 1, count - 1))
                  for count in (2, 3, 6, 15, 255)]
    # Equality boundaries and adjacent frames expose skipped/duplicated phase
    # transitions. The first field is state; the second is the input frame.
    scenarios += [(0, frame, 0, 6, (2, 3)) for frame in (0x161, 0x164, 0x166, 0x167)]
    scenarios += [(1, frame, 0, 6, (2, 3)) for frame in (0x166, 0x168)]
    scenarios += [(2, frame, 0, 6, (2, 3)) for frame in (0x76, 0x78)]
    scenarios += [(3, frame, 0, 6, (2, 3)) for frame in (0x46, 0x48)]
    scenarios += [(4, frame, 0, 6, (2, 3)) for frame in (0x166, 0x168)]
    scenarios += [(5, frame, 0, 6, (2, 3)) for frame in (0xB2, 0xB4)]
    # Revisit the two camera-create predicates and countdown edge values.
    scenarios += [(0, 0x165, 0, 6, (2, 3)) for _ in range(4)]
    for scenario_index, (state, frame, global_flag, roster_count, rng_pair) in enumerate(scenarios):
        shared_logs[original].clear()
        shared_logs[candidate].clear()
        for machine in (original, candidate):
            machine.cpu.mem_write(0x801A5B44, struct.pack(">I", GAME))
            machine.cpu.mem_write(GAME + 0x2D89C, struct.pack(">I", global_flag))
            machine.cpu.mem_write(GAME + 0x2D894, struct.pack(">I", AUDIO))
            machine.cpu.mem_write(GAME + 0x2D878, struct.pack(">I", CAMERA))
            machine.cpu.mem_write(GAME + 0x4F4, struct.pack(">I", ROSTER))
            roster = bytearray(0x1C50)
            roster[0x1C48] = roster_count
            machine.cpu.mem_write(ROSTER, bytes(roster))
            camera = bytearray(0x260)
            if state == 4 and frame == 0x167:
                camera[0x25] = camera[0x4D] = 1
                camera[0x244] = 2
            machine.cpu.mem_write(CAMERA, bytes(camera))
            audio = bytearray(0x40)
            audio[0x1F] = 0xC7
            machine.cpu.mem_write(AUDIO, bytes(audio))
            obj = bytearray(0x4700)
            obj[0x4668] = state
            struct.pack_into(">I", obj, 0x3F28, frame)
            countdowns = (0, 1, 2, -1)
            countdown = (countdowns[scenario_index % len(countdowns)]
                         if state == 0 and frame == 0x165 and scenario_index >= 33
                         else (1 if state == 0 and frame == 0x165 else 7))
            struct.pack_into(">i", obj, 0x3F24, countdown)
            if state == 0 and frame == 0x165 and scenario_index % 4 == 1:
                struct.pack_into(">i", obj, 0x45E4, 1)
            if state == 0 and frame == 0x165 and scenario_index % 4 == 2:
                obj[0x45E0] = 4
            if state == 2 and frame == 0x77:
                struct.pack_into(">fff", obj, 0x3270, 1.25, -2.5, 3.75)
                struct.pack_into(">fff", obj, 0x3270 + 0xBFC, -4.0, 5.5, -6.25)
            obj[0x45E0] = obj[0x45E1] = 0xC7
            if state == 4 and frame == 0x167:
                obj[0x45E0], obj[0x45E1] = 0, 1
            machine.cpu.mem_write(SELF, bytes(obj))
        helper_logs = {original: [], candidate: []}
        for machine in (original, candidate):
            if (state == 2 and frame == 0x77) or (state == 5 and frame == 0xB3):
                random_values = iter(rng_pair if state == 2 else (5,))
                def stub_external(cpu, address, size, user_data, log=helper_logs[machine], values=random_values):
                    arg_count = 2 if address in (0x80004C18, 0x80079E4C) else 5
                    args = tuple(cpu.reg_read(UC_PPC_REG_3 + i) for i in range(arg_count))
                    log.append((address, args))
                    if address == 0x80004C18:
                        cpu.reg_write(UC_PPC_REG_3, next(values, 3))
                    cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
                for address in (0x80004C18, 0x80079E4C, 0x8007A30C):
                    machine.cpu.hook_add(UC_HOOK_CODE, stub_external, begin=address, end=address)
        original.call(NAME, SELF)
        candidate.call(NAME, SELF)
        expected_shared = [(0x80068674, SELF), (0x80068A18, SELF),
                           (0x80068CF4, SELF)]
        if shared_logs[original] != expected_shared or shared_logs[candidate] != expected_shared:
            raise AssertionError(f"shared effector call order/arguments differ: {shared_logs}")
        if shared_logs[original] != shared_logs[candidate]:
            raise AssertionError(f"shared effector trace differs: {shared_logs}")
        if state == 2 and frame == 0x77 and helper_logs[original] != helper_logs[candidate]:
            raise AssertionError(f"state-2 dependency arguments differ: {helper_logs}")
        if original.cpu.reg_read(UC_PPC_REG_1) != STACK or candidate.cpu.reg_read(UC_PPC_REG_1) != STACK:
            raise AssertionError(f"stack pointer not restored state={state} frame={frame} original={original.cpu.reg_read(UC_PPC_REG_1):#x} candidate={candidate.cpu.reg_read(UC_PPC_REG_1):#x}")
        if bytes(original.cpu.mem_read(CAMERA, 0x260)) != bytes(candidate.cpu.mem_read(CAMERA, 0x260)):
            raise AssertionError("camera object mismatch")
        if bytes(original.cpu.mem_read(AUDIO, 0x40)) != bytes(candidate.cpu.mem_read(AUDIO, 0x40)):
            raise AssertionError("audio object mismatch")
        old = bytes(original.cpu.mem_read(SELF, 0x4700))
        new = bytes(candidate.cpu.mem_read(SELF, 0x4700))
        if old != new:
            offset = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
            raise AssertionError(f"object mismatch state={state} frame={frame} flag={global_flag} offset={offset:#x}")
        cases.append({"state": state, "frame": frame, "global_reset_flag": global_flag, "roster_count": roster_count if state == 2 else None, "rng_returns": list(rng_pair) if state == 2 else [], "dependency_calls": len(helper_logs[original]) if state == 2 and frame == 0x77 else 0})
    tracked = ["research/beach_event_candidates.cpp", "asm/SpecialEvents/SE_Beach.s",
               "tools/verify_beach_state.py", "tools/ppc_harness.py", "tools/dol.py",
               "tools/local/research-config.json"]
    report = {"status": "passed", "address": ADDR,
              "scope": "Full 880-byte state-machine differential across all seven state values, every transition equality and adjacent frame boundaries, countdown and camera-create predicates, roster counts 2, 3, 6, 15 and 255, deterministic RNG returns, audio/camera state, and full event object. Compares the three shared per-frame effector calls in order and arguments while bypassing their separate bodies; character initialization/configuration and random helpers are deterministic argument-logged dependency stubs.",
              "dol_sha1": dol.sha1, "source_sha256": {"baserom.dol": sha(dol_path), **{path: sha(ROOT / path) for path in tracked}},
              "elf_path": "build/research/beach_event_candidates.elf", "elf_sha256": sha(elf),
              "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDR},
              "shared_effector_calls_per_case": ["func_80068674", "func_80068A18", "func_80068CF4"],
              "cases": cases}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT)}, indent=2))

if __name__ == "__main__": main()



