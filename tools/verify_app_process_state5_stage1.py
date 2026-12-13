"""Differentially verify state-5 frontend stage-1 mode-2/3 setup."""
import hashlib
import itertools
import json
import os
import struct
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME, ENTRY, JOIN = "APP_ProcessState5Stage1Path__Fv", 0x8000D8D4, 0x8000F0E8
REPORT = ROOT / "build/research/app-process-state5-stage1-verification.json"
GAME_PTR, GAME, FRONTEND = 0x801A5B44, 0x80100000, 0x80144000
SERVICES = {
    "func_80008BA0": (0x80008BA0, 1), "func_80009234": (0x80009234, 1),
    "InformNewGameFrame__13CEventManager": (0x8000371C, 1),
    "TIME_UpdateGameFrameCounter__Fv": (0x80029F08, 0),
    "func_80006650": (0x80006650, 2), "func_8007B0A4": (0x8007B0A4, 4),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/app_process_candidates.cpp"
    obj, elf, script = out / "app_process_candidates.o", out / "app_process_state5_stage1.elf", out / "app_process_state5_stage1.ld"
    script.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n" +
                      "\n".join(f"PROVIDE({name} = 0x{address:08X});" for name, (address, _) in SERVICES.items()) + "\n",
                      encoding="utf-8")
    env = os.environ.copy()
    for key, leaf in (("ZIG_GLOBAL_CACHE_DIR", "app-state5-stage1-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "app-state5-stage1-zig-local")):
        cache = ROOT / "build" / leaf
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    cc = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
          "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off",
          "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT),
          "-I", str(ROOT / "include"), "-c", str(source), "-o", str(obj)]
    ld = [str(linker), "-m", "elf32ppc", "-T", str(script), "--unresolved-symbols=ignore-all", str(obj), "-o", str(elf)]
    subprocess.run(cc, cwd=ROOT, env=env, check=True)
    subprocess.run(ld, cwd=ROOT, check=True)
    versions = {"zig": subprocess.run([str(zig), "version"], capture_output=True, text=True, check=True).stdout.strip(),
                "linker": subprocess.run([str(linker), "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0]}
    return source, obj, elf, script, cc, ld, versions


def fixture(frame_mask, mode, team_flag, values, level, team_counts=None):
    result = {
        GAME_PTR: struct.pack(">I", GAME),
        0x800FC1F0: struct.pack(">I", 0x80141000),
        0x800FC218: struct.pack(">I", 0x80142000),
        GAME + 0x500: struct.pack(">I", frame_mask),
        GAME + 0x4FC: struct.pack(">I", 0x80145000),
        GAME + 0x2D884: struct.pack(">I", 0x80146000),
        GAME + 0x2D894: struct.pack(">I", 0x80147000),
        GAME + 0x518: struct.pack(">I", FRONTEND),
        0x80194BB8: bytes((5, 5, 0xA5, 1, 0x5A)),
        FRONTEND + 0x433: bytes((1,)),
        FRONTEND + 0x434: bytes((0xB6,)),
        FRONTEND + 0x56B: bytes(values[:2]),
        FRONTEND + 0x582: bytes(values[2:]),
        FRONTEND + 0x57A: b"\x91",
        FRONTEND + 0x5BD: bytes((level,)),
        FRONTEND + 0x5BE: bytes((mode,)),
        FRONTEND + 0x5BF: bytes((team_flag,)),
    }
    if team_counts is not None:
        result[FRONTEND + 0x5BC] = bytes((len(team_counts),))
        for team, requested_count in enumerate(team_counts):
            slot = team * 0x17
            count = 2 if team == 1 and team_flag == 2 else requested_count
            result[FRONTEND + 0x563 + slot] = bytes((count,))
            payload = bytes(values[(team + member) % len(values)] for member in range(count))
            result[FRONTEND + 0x56B + slot] = payload
    return result


class Runner:
    def __init__(self, machine, original):
        self.machine, self.cpu, self.original, self.trace = machine, machine.cpu, original, []
        for name, (address, argc) in SERVICES.items():
            def hook(uc, pc, size, user, label=name, target=address, count=argc, runner=self):
                if pc != target:
                    return
                args = tuple(uc.reg_read(UC_PPC_REG_3 + i) for i in range(count))
                if label == "func_8007B0A4":
                    payload = bytes(uc.mem_read(args[3], args[2]))
                    runner.trace.append((label, (args[0], args[1], args[2], payload)))
                else:
                    runner.trace.append((label, args))
            self.cpu.hook_add(UC_HOOK_CODE, hook)
        if original:
            self.cpu.hook_add(UC_HOOK_CODE, self.stop_hook)

    def stop_hook(self, uc, pc, size, user):
        if pc == JOIN:
            uc.emu_stop()

    def run(self, initial):
        cpu = self.cpu
        self.trace.clear()
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        for address, value in initial.items():
            cpu.mem_write(address, value)
        for address, _ in SERVICES.values():
            cpu.mem_write(address, struct.pack(">I", 0x4E800020))
        cpu.ctl_flush_tb()
        start = ENTRY if self.original else self.machine.symbols[NAME]
        cpu.emu_start(start, STOP, count=100000)
        target = JOIN if self.original else STOP
        if cpu.reg_read(UC_PPC_REG_PC) != target:
            raise AssertionError(f"stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}; expected {target:#x}")
        expected_sp = STACK - 0x108 if self.original else STACK
        if cpu.reg_read(UC_PPC_REG_1) != expected_sp:
            raise AssertionError("stack boundary mismatch")
        return list(self.trace)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    source, obj, elf, script, cc, ld, versions = build()
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original_machine = PowerPCMachine(dol, {NAME: (ENTRY, None)})
    candidate_machine = PowerPCMachine(dol, {NAME: (ENTRY, None)}, elf=elf)
    original, candidate = Runner(original_machine, True), Runner(candidate_machine, False)
    cases = []
    scenarios = [(mask, mode, team_flag, values, level, None)
                 for mask, mode, team_flag, values, level in itertools.product(
                     (0, 0x100), (2, 3), (0, 2),
                     ((0, 1, 0x7F, 0xFF), (0x11, 0x22, 0x33, 0x44)), (0, 3, 255))]
    team_patterns = ((), (1,), (0, 2), (1, 1, 1), (2, 1, 2))
    scenarios.extend((mask, mode, team_flag, (0x11, 0x22, 0x33, 0x44), level, counts)
                     for mask, mode, team_flag, counts, level in itertools.product(
                         (0, 0x100), (4, 5), (0, 2), team_patterns, (0, 3, 255)))
    scenarios.extend((mask, mode, team_flag, values, level, None)
                     for mask, mode, team_flag, values, level in itertools.product(
                         (0, 0x100), (0, 1, 6, 255), (0, 2),
                         ((0, 1, 0x7F, 0xFF), (0x11, 0x22, 0x33, 0x44)), (0, 3, 255)))
    for mask, mode, team_flag, values, level, team_counts in scenarios:
        initial = fixture(mask, mode, team_flag, values, level, team_counts)
        expected, actual = original.run(initial), candidate.run(initial)
        if expected != actual:
            raise AssertionError(f"trace mismatch mask={mask:#x}, mode={mode}, team={team_flag}, bytes={values}, level={level}: {expected!r} != {actual!r}")
        original_game = bytes(original.cpu.mem_read(GAME, 0x2D900))
        candidate_game = bytes(candidate.cpu.mem_read(GAME, 0x2D900))
        original_front = bytes(original.cpu.mem_read(FRONTEND, 0x600))
        candidate_front = bytes(candidate.cpu.mem_read(FRONTEND, 0x600))
        original_state = bytes(original.cpu.mem_read(0x80194BB8, 5))
        candidate_state = bytes(candidate.cpu.mem_read(0x80194BB8, 5))
        if (original_game, original_front, original_state) != (candidate_game, candidate_front, candidate_state):
            raise AssertionError(f"memory mismatch mask={mask:#x}, mode={mode}, team={team_flag}, values={values}, level={level}")
        cases.append({"frame_mask": mask, "match_mode": mode, "team_flag": team_flag,
                      "source_bytes": list(values), "team_slot_counts": team_counts, "level": level, "trace": [
                          [name, [f"0x{x:08X}" if isinstance(x, int) else x.hex() for x in args]]
                          for name, args in expected],
                      "frontend_stage_after": original_front[0x433], "state_after": list(original_state)})
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path), "research/app_process_candidates.cpp": sha(source),
                          "tools/verify_app_process_state5_stage1.py": sha(Path(__file__)),
                          "build/research/app_process_state5_stage1.ld": sha(script)},
        "elf_path": "build/research/app_process_state5_stage1.elf", "elf_sha256": sha(elf),
        "object_path": "build/research/app_process_candidates.o", "object_sha256": sha(obj),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ENTRY}, "cases": cases,
        "compile_command": cc, "link_command": ld, "tool_versions": versions,
        "dependency_doubles": {name: {"address": f"0x{address:08X}", "behavior": "records arguments and returns"}
                               for name, (address, _) in SERVICES.items()},
        "scope": "APP_Process state-5 frontend stage 1 across mode-2/3 fixed payloads, mode-4/5 team-slot aggregation, and the default two/three-byte payload branch, through the shared stage increment and common-tail join. Compares controller reset, conditional match-byte writes, exact audio cue arguments/payload, frontend/game/state memory and stack boundary. Dependency internals remain outside this path claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT),
                      "elf_sha256": report["elf_sha256"], "object_sha256": report["object_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
