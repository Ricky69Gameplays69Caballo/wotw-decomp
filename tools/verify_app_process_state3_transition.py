"""Differentially verify the ready state-3 match-loading transition."""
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

NAME, ENTRY, JOIN = "APP_ProcessState3MatchTransitionPath__Fv", 0x8000D8D4, 0x8000F0E8
REPORT = ROOT / "build/research/app-process-state3-transition-verification.json"
GAME_PTR, GAME, FRONTEND = 0x801A5B44, 0x80100000, 0x80144000
SERVICES = {
    "func_80008BA0": (0x80008BA0, 1), "func_80009234": (0x80009234, 1),
    "InformNewGameFrame__13CEventManager": (0x8000371C, 1),
    "TIME_UpdateGameFrameCounter__Fv": (0x80029F08, 0),
    "func_80006450": (0x80006450, 1), "func_800091B8": (0x800091B8, 1),
    "func_80007634": (0x80007634, 1), "func_80014FC4": (0x80014FC4, 1),
    "func_8007AE9C": (0x8007AE9C, 1), "func_8007AC50": (0x8007AC50, 1),
    "func_8001599C": (0x8001599C, 1), "func_80003604": (0x80003604, 4),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/app_process_candidates.cpp"
    obj, elf, script = out / "app_process_candidates.o", out / "app_process_state3_transition.elf", out / "app_process_state3_transition.ld"
    script.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n" +
                      "\n".join(f"PROVIDE({name} = 0x{address:08X});" for name, (address, _) in SERVICES.items()) + "\n",
                      encoding="utf-8")
    env = os.environ.copy()
    for key, leaf in (("ZIG_GLOBAL_CACHE_DIR", "app-state3-transition-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "app-state3-transition-zig-local")):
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


def fixture(previous_state3, stage, old_flag):
    return {
        GAME_PTR: struct.pack(">I", GAME),
        0x800FC1F0: struct.pack(">I", 0x80141000),
        0x800FC218: struct.pack(">I", 0x80142000),
        GAME + 0x500: struct.pack(">I", 0),
        GAME + 0x4FC: struct.pack(">I", 0x80145000),
        GAME + 0x510: struct.pack(">I", 0x80146000),
        GAME + 0x518: struct.pack(">I", FRONTEND),
        GAME + 0x2D884: struct.pack(">I", 0x80147000),
        GAME + 0x2D894: struct.pack(">I", 0x80148000),
        0x80194BB8: bytes((3, 3, 0xAA, previous_state3, 0x55)),
        0x801736D0: struct.pack(">I", old_flag),
        FRONTEND + 0x433: bytes((stage,)),
        FRONTEND + 0x434: bytes((0xB6,)),
    }


class Runner:
    def __init__(self, machine, original):
        self.machine, self.cpu, self.original, self.trace = machine, machine.cpu, original, []
        for name, (address, argc) in SERVICES.items():
            def hook(uc, pc, size, user, label=name, target=address, count=argc, runner=self):
                if pc == target:
                    runner.trace.append((label, tuple(uc.reg_read(UC_PPC_REG_3 + i) for i in range(count))))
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
        # This fixture selects the ready continuation after the frontend poll.
        cpu.mem_write(0x80014FC4, struct.pack(">II", 0x38600001, 0x4E800020))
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
    for previous_state3, stage, old_flag in itertools.product((0, 1, 255), (0, 5, 255), (0, 1)):
        initial = fixture(previous_state3, stage, old_flag)
        expected, actual = original.run(initial), candidate.run(initial)
        if expected != actual:
            raise AssertionError(f"trace mismatch {previous_state3}/{stage}/{old_flag}: {expected!r} != {actual!r}")
        original_game = bytes(original.cpu.mem_read(GAME, 0x2D900))
        candidate_game = bytes(candidate.cpu.mem_read(GAME, 0x2D900))
        original_front = bytes(original.cpu.mem_read(FRONTEND, 0x500))
        candidate_front = bytes(candidate.cpu.mem_read(FRONTEND, 0x500))
        original_state = bytes(original.cpu.mem_read(0x80194BB8, 5))
        candidate_state = bytes(candidate.cpu.mem_read(0x80194BB8, 5))
        original_flag = bytes(original.cpu.mem_read(0x801736D0, 4))
        candidate_flag = bytes(candidate.cpu.mem_read(0x801736D0, 4))
        if (original_game, original_front, original_state, original_flag) != (candidate_game, candidate_front, candidate_state, candidate_flag):
            raise AssertionError(f"memory mismatch {previous_state3}/{stage}/{old_flag}")
        cases.append({"previous_state3": previous_state3, "frontend_stage": stage, "old_transition_flag": old_flag,
                      "transition_flag_after": struct.unpack(">I", original_flag)[0],
                      "application_state_after": list(original_state), "frontend_stage_after": list(original_front[0x433:0x435]),
                      "trace": [[name, [f"0x{x:08X}" for x in args]] for name, args in expected]})
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path), "research/app_process_candidates.cpp": sha(source),
                          "tools/verify_app_process_state3_transition.py": sha(Path(__file__)),
                          "build/research/app_process_state3_transition.ld": sha(script)},
        "elf_path": "build/research/app_process_state3_transition.elf", "elf_sha256": sha(elf),
        "object_path": "build/research/app_process_candidates.o", "object_sha256": sha(obj),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ENTRY}, "cases": cases,
        "compile_command": cc, "link_command": ld, "tool_versions": versions,
        "dependency_doubles": {name: {"address": f"0x{address:08X}", "behavior": "records arguments and returns; frontend transition readiness is fixture-controlled"}
                               for name, (address, _) in SERVICES.items()},
        "scope": "APP_Process state-3 unpaused, frontend-ready match-loading transition through common-tail join 0x8000F0E8. Compares service ordering/arguments, transition flag, state bytes, frontend stages and game globals. Dependencies are return-only hooks. The pause-mask and frontend-not-ready early-outs and the later match loop remain outside this path claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT),
                      "elf_sha256": report["elf_sha256"], "object_sha256": report["object_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
