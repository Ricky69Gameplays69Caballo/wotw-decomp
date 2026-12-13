"""Differentially verify APP_Process state-0 ready camera transition."""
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

NAME, ENTRY, JOIN = "APP_ProcessState0ReadyPath__Fv", 0x8000D8D4, 0x8000F0E8
REPORT = ROOT / "build/research/app-process-state0-ready-verification.json"
GAME_PTR, GAME, LOADER, VTABLE, CALLBACK, FRONTEND = 0x801A5B44, 0x80100000, 0x80141000, 0x80142000, 0x80143000, 0x80144000
SERVICES = {
    "func_80008BA0": (0x80008BA0, 1), "func_80009234": (0x80009234, 1),
    "InformNewGameFrame__13CEventManager": (0x8000371C, 1),
    "TIME_UpdateGameFrameCounter__Fv": (0x80029F08, 0),
    "func_80006450": (0x80006450, 1), "func_800064C4": (0x800064C4, 2),
    "func_8000A468": (0x8000A468, 1), "func_80015800": (0x80015800, 1),
    "CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21": (0x8002A090, 4),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/app_process_candidates.cpp"
    obj, elf, script = out / "app_process_candidates.o", out / "app_process_state0_ready.elf", out / "app_process_state0_ready.ld"
    script.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n" +
                      "\n".join(f"PROVIDE({name} = 0x{address:08X});" for name, (address, _) in SERVICES.items()) + "\nPROVIDE(func_80082874 = 0x80082874);\n",
                      encoding="utf-8")
    env = os.environ.copy()
    for key, leaf in (("ZIG_GLOBAL_CACHE_DIR", "app-state0-ready-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "app-state0-ready-zig-local")):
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


def fixture(frame_mask):
    return {
        GAME_PTR: struct.pack(">I", GAME),
        0x800FC1F0: struct.pack(">I", 0x80144000),
        0x800FC218: struct.pack(">I", 0x80145000),
        GAME + 0x500: struct.pack(">I", frame_mask),
        GAME + 0x4FC: struct.pack(">I", 0x80146000),
        GAME + 0x2D884: struct.pack(">I", 0x80147000),
        GAME + 0x2D898: struct.pack(">I", LOADER),
        GAME + 0x2D878: struct.pack(">I", 0x80148000),
        GAME + 0x518: struct.pack(">I", FRONTEND),
        FRONTEND + 0x433: b"\xA5", FRONTEND + 0x434: b"\x5A",
        LOADER + 8: struct.pack(">I", VTABLE),
        VTABLE + 0x18: struct.pack(">h", 12),
        VTABLE + 0x1C: struct.pack(">I", CALLBACK),
        0x80194BB8: bytes((0, 0, 0, 0, 0)),
        0x800FCC8D: b"\xA5",
        0x801E0000: struct.pack(">I", 0x4E800020),
        CALLBACK: struct.pack(">I", 0x4E800020),
    }


class Runner:
    def __init__(self, machine, original):
        self.machine, self.cpu, self.original, self.trace = machine, machine.cpu, original, []
        for name, (address, argc) in SERVICES.items():
            def hook(uc, pc, size, user, label=name, target=address, count=argc, runner=self):
                if pc == target:
                    args = tuple(uc.reg_read(UC_PPC_REG_3 + i) for i in range(count))
                    if label == "CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21":
                        vectors = tuple(bytes(uc.mem_read(pointer, 12)) for pointer in args[1:4])
                        runner.trace.append((label, (args[0], *vectors)))
                    else:
                        runner.trace.append((label, args))
            self.cpu.hook_add(UC_HOOK_CODE, hook)

        def callback(uc, pc, size, user, runner=self):
            if pc == CALLBACK:
                runner.trace.append(("frontend-virtual-callback", (uc.reg_read(UC_PPC_REG_3),)))
        self.cpu.hook_add(UC_HOOK_CODE, callback)
        if original:
            self.cpu.hook_add(UC_HOOK_CODE, self.stop_hook)

    def stop_hook(self, uc, pc, size, user):
        if pc == JOIN:
            uc.emu_stop()

    def run(self, initial, poll_result, readiness):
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
        # Fixture-controlled return values: li r3,value; blr.
        cpu.mem_write(0x800064C4, struct.pack(">II", 0x38600000 | poll_result, 0x4E800020))
        cpu.mem_write(0x8000A468, struct.pack(">II", 0x38600000 | readiness, 0x4E800020))
        cpu.ctl_flush_tb()
        start = ENTRY if self.original else self.machine.symbols[NAME]
        cpu.emu_start(start, STOP, count=100000)
        target = JOIN if self.original else STOP
        if cpu.reg_read(UC_PPC_REG_PC) != target:
            raise AssertionError(f"stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}; expected {target:#x}")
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
    original_machine = PowerPCMachine(dol, {NAME: (ENTRY, "gpr")})
    candidate_machine = PowerPCMachine(dol, {NAME: (ENTRY, "gpr")}, elf=elf)
    original, candidate = Runner(original_machine, True), Runner(candidate_machine, False)
    cases = []
    for mask, poll, ready in itertools.product((0, 0x100), (0, 1, 0x80, 0xFF), (1,)):
        initial = fixture(mask)
        expected_trace, expected_return = original.run(initial, poll, ready)
        actual_trace, actual_return = candidate.run(initial, poll, ready)
        if expected_trace != actual_trace or expected_return != actual_return:
            raise AssertionError(f"trace/result mismatch {mask:#x}/{poll}/{ready}: {expected_trace!r}/{expected_return:#x} != {actual_trace!r}/{actual_return:#x}")
        original_state = bytes(original.cpu.mem_read(0x80194BB8, 5))
        candidate_state = bytes(candidate.cpu.mem_read(0x80194BB8, 5))
        original_game = bytes(original.cpu.mem_read(GAME, 0x2D900))
        candidate_game = bytes(candidate.cpu.mem_read(GAME, 0x2D900))
        original_poll = original.cpu.mem_read(0x800FCC8D, 1)
        candidate_poll = candidate.cpu.mem_read(0x800FCC8D, 1)
        if (original_state, original_game, original_poll) != (candidate_state, candidate_game, candidate_poll):
            raise AssertionError(f"memory mismatch {mask:#x}/{poll}/{ready}")
        cases.append({"frame_mask": mask, "controller_poll_return": poll, "readiness_return": ready,
                      "stored_poll_byte": original_poll[0], "readiness_result": f"0x{expected_return:08X}",
                      "trace": [[name, [f"0x{x:08X}" if isinstance(x, int) else x.hex() for x in args]] for name, args in expected_trace]})
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path), "research/app_process_candidates.cpp": sha(source),
                          "tools/verify_app_process_state0_ready.py": sha(Path(__file__)),
                          "build/research/app_process_state0_ready.ld": sha(script)},
        "elf_path": "build/research/app_process_state0_ready.elf", "elf_sha256": sha(elf),
        "object_path": "build/research/app_process_candidates.o", "object_sha256": sha(obj),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ENTRY}, "cases": cases,
        "compile_command": cc, "link_command": ld, "tool_versions": versions,
        "dependency_doubles": {name: {"address": f"0x{address:08X}", "behavior": "records arguments; controller/readiness helpers have fixture-controlled results"}
                               for name, (address, _) in SERVICES.items()},
        "dynamic_virtual_callback": {"address": f"0x{CALLBACK:08X}", "behavior": "records adjusted this pointer and returns"},
        "scope": "APP_Process state-0 ready branch through the common-tail join at 0x8000F0E8. Compares ordered service calls, adjusted virtual callback, application/frontend state, poll byte, stack boundary, and camera vector payloads. The camera view-matrix service is recorded and stubbed, so its matrix calculation is outside this orchestration claim; function 0x80082874 memset executes from the original DOL in both runs.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT),
                      "elf_sha256": report["elf_sha256"], "object_sha256": report["object_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
