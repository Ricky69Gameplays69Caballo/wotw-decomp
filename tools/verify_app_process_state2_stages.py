"""Verify APP_Process state-2 frontend-load stages 2, 3 and 4."""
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
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC

NAME, ORIGINAL_ENTRY, COMMON_TAIL = "APP_ProcessState2FrontendStage24Path__Fv", 0x8000D8D4, 0x8000F0E8
REPORT = ROOT / "build/research/app-process-state2-stages-verification.json"
GAME_PTR, GAME, FRONTEND = 0x801A5B44, 0x80100000, 0x80140000
SERVICES = {
    "func_80008BA0": (0x80008BA0, 1), "func_80009234": (0x80009234, 1),
    "InformNewGameFrame__13CEventManager": (0x8000371C, 1),
    "TIME_UpdateGameFrameCounter__Fv": (0x80029F08, 0),
    "LoadData__9CFrontEndUc": (0x800156E4, 2),
    "Initialise__9CFrontEndUcUc": (0x80014544, 3),
    "SetAnalogToDigitalCopying__12CControllersb": (0x80006650, 2),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/app_process_candidates.cpp"
    obj, elf, script = out / "app_process_candidates.o", out / "app_process_state2_stages.elf", out / "app_process_state2_stages.ld"
    script.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n" +
                      "\n".join(f"PROVIDE({name} = 0x{addr:08X});" for name, (addr, _) in SERVICES.items()) + "\n",
                      encoding="utf-8")
    env = os.environ.copy()
    for key, leaf in (("ZIG_GLOBAL_CACHE_DIR", "app-process-state2-zig-global-cache"),
                      ("ZIG_LOCAL_CACHE_DIR", "app-process-state2-zig-local-cache")):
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


def make_fixture(stage, frame_mask, match_state, mode_byte):
    return {
        GAME_PTR: struct.pack(">I", GAME), 0x800FC1F0: struct.pack(">I", 0x80141000),
        0x800FC218: struct.pack(">I", 0x80142000), GAME + 0x500: struct.pack(">I", frame_mask),
        GAME + 0x2D884: struct.pack(">I", 0x80143000), GAME + 0x518: struct.pack(">I", FRONTEND),
        GAME + 0x4FC: struct.pack(">I", 0x80144000), 0x800FCC8D: bytes([mode_byte]),
        0x80194BB8: bytes((2, 2, 0, 0, match_state)),
        FRONTEND + 0x433: bytes([stage]), FRONTEND + 0x434: bytes([0xB6]),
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
        if pc == COMMON_TAIL:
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
        start = ORIGINAL_ENTRY if self.original else self.machine.symbols[NAME]
        cpu.emu_start(start, STOP, count=100000)
        target = COMMON_TAIL if self.original else STOP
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
    original_machine = PowerPCMachine(dol, {NAME: (ORIGINAL_ENTRY, None)})
    candidate_machine = PowerPCMachine(dol, {NAME: (ORIGINAL_ENTRY, None)}, elf=elf)
    original, candidate = Runner(original_machine, True), Runner(candidate_machine, False)
    cases = []
    for stage, frame_mask, match_state, mode_byte in itertools.product(
            (2, 3, 4), (0, 0x100), (0, 1, 0xFF), (0, 7, 255)):
        initial = make_fixture(stage, frame_mask, match_state, mode_byte)
        expected = original.run(initial)
        actual = candidate.run(initial)
        if expected != actual:
            raise AssertionError(f"trace mismatch for stage={stage}/{frame_mask:#x}/{match_state}/{mode_byte}: {expected!r} != {actual!r}")
        original_game = bytes(original.cpu.mem_read(GAME, 0x2D900))
        candidate_game = bytes(candidate.cpu.mem_read(GAME, 0x2D900))
        original_frontend = bytes(original.cpu.mem_read(FRONTEND, 0x500))
        candidate_frontend = bytes(candidate.cpu.mem_read(FRONTEND, 0x500))
        original_state = bytes(original.cpu.mem_read(0x80194BB8, 5))
        candidate_state = bytes(candidate.cpu.mem_read(0x80194BB8, 5))
        if (original_game != candidate_game or original_frontend != candidate_frontend or
                original_state != candidate_state):
            raise AssertionError(f"global/state mismatch for stage={stage}/{frame_mask:#x}/{match_state}/{mode_byte}")
        cases.append({"frontend_stage": stage, "frame_mask": frame_mask,
                      "selection_byte": match_state, "mode_byte": mode_byte,
                      "trace": [[name, [f"0x{x:08X}" for x in args]] for name, args in expected],
                      "stage_after": original_frontend[0x433], "state_after": list(original_state)})
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path), "research/app_process_candidates.cpp": sha(source),
                          "tools/verify_app_process_state2_stages.py": sha(Path(__file__)),
                          "build/research/app_process_state2_stages.ld": sha(script)},
        "elf_path": "build/research/app_process_state2_stages.elf", "elf_sha256": sha(elf),
        "object_path": "build/research/app_process_candidates.o", "object_sha256": sha(obj),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ORIGINAL_ENTRY},
        "cases": cases, "compile_command": cc, "link_command": ld, "tool_versions": versions,
        "dependency_doubles": {name: {"address": f"0x{address:08X}", "behavior": "records arguments and returns"}
                               for name, (address, _) in SERVICES.items()},
        "scope": "APP_Process state-2 frontend data-load stages 2, 3 and 4 through the shared stage increment and common-tail join. Other stage values (including 0, 1 and 5) are not covered. LoadData, frontend initialization, and controller helper bodies are return-only hooks and outside the stage-dispatch claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT),
                      "elf_sha256": report["elf_sha256"], "object_sha256": report["object_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
