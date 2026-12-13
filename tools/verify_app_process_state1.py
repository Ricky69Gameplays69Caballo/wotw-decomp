"""Differentially verify APP_Process's state-1 frontend-ready transition."""
import hashlib
import itertools
import json
import os
from pathlib import Path
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME, ORIGINAL_ENTRY = "APP_ProcessState1Path__Fv", 0x8000D8D4
NOT_READY_JOIN, READY_JOIN = 0x8000F0E8, 0x8000F0E8
REPORT = ROOT / "build/research/app-process-state1-verification.json"
GAME_PTR, GAME, MATCH, LOADER = 0x801A5B44, 0x80100000, 0x80140000, 0x80141000
SERVICES = {
    "func_80008BA0": (0x80008BA0, 1), "func_80009234": (0x80009234, 1),
    "InformNewGameFrame__13CEventManager": (0x8000371C, 1),
    "TIME_UpdateGameFrameCounter__Fv": (0x80029F08, 0),
    "func_8000A3E4": (0x8000A3E4, 1), "func_8000A470": (0x8000A470, 1),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/app_process_candidates.cpp"
    obj, elf, script = out / "app_process_candidates.o", out / "app_process_state1.elf", out / "app_process_state1.ld"
    script.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n" +
                      "\n".join(f"PROVIDE({name} = 0x{addr:08X});" for name, (addr, _) in SERVICES.items()) + "\n",
                      encoding="utf-8")
    env = os.environ.copy()
    for key, leaf in (("ZIG_GLOBAL_CACHE_DIR", "app-process-state1-zig-global-cache"),
                      ("ZIG_LOCAL_CACHE_DIR", "app-process-state1-zig-local-cache")):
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


def fixture(mask, state3):
    return {
        GAME_PTR: struct.pack(">I", GAME),
        0x800FC1F0: struct.pack(">I", 0x80142000),
        0x800FC218: struct.pack(">I", 0x80143000),
        GAME + 0x500: struct.pack(">I", mask),
        GAME + 0x2D884: struct.pack(">I", 0x80144000),
        GAME + 0x2D898: struct.pack(">I", LOADER),
        GAME + 0x518: struct.pack(">I", MATCH),
        0x80194BB8: bytes((1, 1, 0, state3)),
        MATCH + 0x433: bytes([0xA5]),
        MATCH + 0x434: bytes([0x5A]),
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
        if pc in (NOT_READY_JOIN, READY_JOIN):
            uc.emu_stop()

    def run(self, initial, readiness):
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
        cpu.mem_write(SERVICES["func_8000A470"][0], struct.pack(">II", 0x38600000 | readiness, 0x4E800020))
        cpu.ctl_flush_tb()
        start = ORIGINAL_ENTRY if self.original else self.machine.symbols[NAME]
        cpu.emu_start(start, STOP, count=100000)
        target = (READY_JOIN if readiness else NOT_READY_JOIN) if self.original else STOP
        if cpu.reg_read(UC_PPC_REG_PC) != target:
            raise AssertionError(f"readiness={readiness}, trace={self.trace!r}, r3={cpu.reg_read(UC_PPC_REG_3):#x}, stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}, expected {target:#x}")
        expected_sp = STACK - 0x108 if self.original else STACK
        if cpu.reg_read(UC_PPC_REG_1) != expected_sp:
            raise AssertionError("stack boundary mismatch")
        return list(self.trace), cpu.reg_read(UC_PPC_REG_3)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    source, obj, elf, script, cc, ld, versions = build()
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original_machine = PowerPCMachine(dol, {NAME: (ORIGINAL_ENTRY, "gpr")})
    candidate_machine = PowerPCMachine(dol, {NAME: (ORIGINAL_ENTRY, "gpr")}, elf=elf)
    original, candidate = Runner(original_machine, True), Runner(candidate_machine, False)
    cases = []
    for mask, state3, readiness in itertools.product((0, 0x100), (0, 1, 0x7F), (0, 1)):
        initial = fixture(mask, state3)
        expected_trace, expected_return = original.run(initial, readiness)
        actual_trace, actual_return = candidate.run(initial, readiness)
        if expected_trace != actual_trace or expected_return != actual_return:
            raise AssertionError(f"call/result mismatch for {mask:#x}/{state3}/{readiness}: {expected_trace!r} != {actual_trace!r}, {expected_return:#x} != {actual_return:#x}")
        original_game = bytes(original.cpu.mem_read(GAME, 0x2D900))
        candidate_game = bytes(candidate.cpu.mem_read(GAME, 0x2D900))
        original_match = bytes(original.cpu.mem_read(MATCH, 0x500))
        candidate_match = bytes(candidate.cpu.mem_read(MATCH, 0x500))
        original_state = bytes(original.cpu.mem_read(0x80194BB8, 4))
        candidate_state = bytes(candidate.cpu.mem_read(0x80194BB8, 4))
        if (original_game != candidate_game or original_match != candidate_match or
                original_state != candidate_state):
            raise AssertionError(f"global/state mismatch for {mask:#x}/{state3}/{readiness}")
        cases.append({"pause_mask": mask, "previous_state3": state3, "readiness_return": readiness,
                      "join": f"0x{READY_JOIN if readiness else NOT_READY_JOIN:08X}",
                      "trace": [[name, [f"0x{x:08X}" for x in args]] for name, args in expected_trace],
                      "return_value": f"0x{expected_return:08X}",
                      "state_after": list(original_state), "match_selection_bytes": list(original_match[0x433:0x435])})
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path), "research/app_process_candidates.cpp": sha(source),
                          "tools/verify_app_process_state1.py": sha(Path(__file__)),
                          "build/research/app_process_state1.ld": sha(script)},
        "elf_path": "build/research/app_process_state1.elf", "elf_sha256": sha(elf),
        "object_path": "build/research/app_process_candidates.o", "object_sha256": sha(obj),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ORIGINAL_ENTRY},
        "cases": cases, "compile_command": cc, "link_command": ld, "tool_versions": versions,
        "dependency_doubles": {name: {"address": f"0x{address:08X}", "behavior": "records arguments and returns; func_8000A470 uses fixture-controlled readiness"}
                               for name, (address, _) in SERVICES.items()},
        "scope": "APP_Process state-1 frontend readiness path through either its not-ready common-tail join or ready loading-path join: call order/arguments, return value, all 0x2D900 game-global bytes, 0x500 match bytes, application state and stack boundary. Loader dependencies are return-only hooks and their internals are outside this transition claim; remaining APP_Process states are not covered.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT),
                      "elf_sha256": report["elf_sha256"], "object_sha256": report["object_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
