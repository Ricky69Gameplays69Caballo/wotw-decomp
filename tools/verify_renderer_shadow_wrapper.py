"""Differentially verify the projected-shadow render-list wrapper."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_5, UC_PPC_REG_6)

NAME = "PSR_ClipAndAddObjectToRenderListAsProjectedShadowReceiver"
ADDRESS = 0x800B6D8C
TARGET = 0x800B8B68
REPORT = ROOT / "build/research/renderer-shadow-wrapper-verification.json"
CASES = ((0x81610000, 0x81611000, 0x81612000, 0),
         (0x81613000, 0x81614000, 0x81615000, 1),
         (0x81616000, 0x81617000, 0x81618000, 0x12345678),
         (0x81619000, 0x8161A000, 0x8161B000, 0xFFFFFFFF))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compile_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/renderer_shadow_wrapper_candidates.cpp"
    obj = out / "renderer_shadow_wrapper_candidates.o"
    elf = out / "renderer_shadow_wrapper_candidates.elf"
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "renderer-shadow-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "renderer-shadow-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    linker_script = ROOT / "research/engine.ld"
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(linker_script),
        "--unresolved-symbols=ignore-all", f"--defsym=PSR_ClipAndAddObjectToRenderList=0x{TARGET:X}",
        str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def main():
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    source = ROOT / "research/renderer_shadow_wrapper_candidates.cpp"
    linker_script = ROOT / "research/engine.ld"
    dol_path = ROOT / "baserom.dol"
    elf = compile_candidate()
    dol = Dol(dol_path)
    functions = {NAME: (ADDRESS, None)}
    machines = [PowerPCMachine(dol, functions), PowerPCMachine(dol, functions, elf=elf)]
    traces = [[], []]
    for slot, machine in enumerate(machines):
        machine.cpu.mem_write(TARGET, bytes.fromhex("4e800020"))

        def observe(cpu, pc, size, user_data, trace_slot=slot):
            if pc == TARGET:
                traces[trace_slot].append(tuple(cpu.reg_read(reg) for reg in
                                                (UC_PPC_REG_3, UC_PPC_REG_4,
                                                 UC_PPC_REG_5, UC_PPC_REG_6)))

        machine.cpu.hook_add(UC_HOOK_CODE, observe)

    for case in CASES:
        for trace in traces:
            trace.clear()
        machines[0].call(NAME, *case)
        machines[1].call(NAME, *case)
        assert traces[0] == traces[1] == [case], (case, traces)
        assert machines[0].cpu.reg_read(UC_PPC_REG_1) == STACK
        assert machines[1].cpu.reg_read(UC_PPC_REG_1) == STACK

    report = {
        "status": "passed",
        "dol_sha1": hashlib.sha1(dol_path.read_bytes()).hexdigest(),
        "source_sha256": {"baserom.dol": sha256(dol_path),
                           "research/renderer_shadow_wrapper_candidates.cpp": sha256(source),
                           "research/engine.ld": sha256(linker_script),
                           "tools/verify_renderer_shadow_wrapper.py": sha256(Path(__file__)),
                           "tools/ppc_harness.py": sha256(ROOT / "tools/ppc_harness.py"),
                           "tools/dol.py": sha256(ROOT / "tools/dol.py")},
        "elf_path": "build/research/renderer_shadow_wrapper_candidates.elf",
        "elf_sha256": sha256(elf),
        "per_function": {NAME: len(CASES)},
        "per_function_addresses": {NAME: ADDRESS},
        "cases": [list(case) for case in CASES],
        "scope": "four arguments are forwarded unchanged to the original render-list routine under four flag values; wrapper stack pointer is restored in both executions",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "function": NAME,
                      "cases": len(CASES), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
