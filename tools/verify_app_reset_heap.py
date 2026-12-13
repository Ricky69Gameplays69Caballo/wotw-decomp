"""Differentially verify APP_ResetMemHeap orchestration against the DOL."""
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_3

TARGET = "APP_ResetMemHeap__Fv"
ADDRESS = 0x8000F3DC
CURSOR = 0x800FCCA4
REPORT = ROOT / "build/research/app-reset-heap-verification.json"
FUNCTIONS = {TARGET: (ADDRESS, None)}
DEPENDENCIES = {
    "PSR_BeforeMemoryFree": (0x800B84D8, 0),
    "PSR_AfterMemoryFree": (0x800B84F8, 0),
    "PSR_SFX_InitSpecialEffects": (0x800BA52C, 2),
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def compile_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source, obj, elf = ROOT / "research/app_heap_candidates.cpp", out / "app_heap_candidates.o", out / "app_heap_candidates.elf"
    script = out / "app_heap_verification.ld"
    script.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } "
                      ".data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n" +
                      "\n".join(f"PROVIDE({n} = 0x{a[0]:08X});" for n, a in DEPENDENCIES.items()) + "\n",
                      encoding="utf-8")
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "app-heap-zig-global-cache"),
                      ("ZIG_LOCAL_CACHE_DIR", "app-heap-zig-local-cache")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    cc = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
          "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off",
          "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT),
          "-I", str(ROOT / "include"), "-c", str(source), "-o", str(obj)]
    ld = [str(linker), "-m", "elf32ppc", "-T", str(script), "--unresolved-symbols=ignore-all",
          str(obj), "-o", str(elf)]
    subprocess.run(cc, cwd=ROOT, env=env, check=True)
    subprocess.run(ld, cwd=ROOT, check=True)
    versions = {
        "zig": subprocess.run([str(zig), "version"], check=True, capture_output=True,
                               text=True).stdout.strip(),
        "linker": subprocess.run([str(linker), "--version"], check=True, capture_output=True,
                                  text=True).stdout.splitlines()[0],
    }
    return source, obj, elf, script, cc, ld, versions


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    source, obj, elf, script, cc, ld, versions = compile_candidate()
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original, candidate = PowerPCMachine(dol, FUNCTIONS), PowerPCMachine(dol, FUNCTIONS, elf=elf)
    traces = [[], []]
    for machine, trace in zip((original, candidate), traces):
        for name, (address, argc) in DEPENDENCIES.items():
            machine.cpu.mem_write(address, struct.pack(">I", 0x4E800020))
            def hook(cpu, pc, size, user, symbol=name, target=address, count=argc, calls=trace):
                if pc == target:
                    calls.append((symbol, tuple(cpu.reg_read(UC_PPC_REG_3 + i) for i in range(count))))
            machine.cpu.hook_add(UC_HOOK_CODE, hook)
        machine.cpu.ctl_flush_tb()

    cases = []
    for cursor in (0, 0xA55AA55A, 0xFFFFFFFF):
        traces[0].clear()
        traces[1].clear()
        for machine in (original, candidate):
            machine.cpu.mem_write(CURSOR, struct.pack(">I", cursor))
        original.call(TARGET, instruction_budget=10000)
        candidate.call(TARGET, instruction_budget=10000)
        expected = [("PSR_BeforeMemoryFree", ()), ("PSR_AfterMemoryFree", ()),
                    ("PSR_SFX_InitSpecialEffects", (0x34, 0x64))]
        for machine in (original, candidate):
            assert machine.cpu.reg_read(UC_PPC_REG_1) == 0x81FFF000, "stack pointer not restored"
        if traces[0] != expected or traces[1] != expected or traces[0] != traces[1]:
            raise AssertionError(f"cursor {cursor:#x}: dependency order/arguments mismatch: {traces}")
        for machine in (original, candidate):
            actual = struct.unpack(">I", bytes(machine.cpu.mem_read(CURSOR, 4)))[0]
            assert actual == 0, (cursor, actual)
        cases.append({"initial_cursor": f"0x{cursor:08X}", "final_cursor": "0x00000000",
                      "dependency_calls": [[name, [f"0x{arg:08X}" for arg in args]]
                                           for name, args in traces[0]],
                      "restored_stack_pointer": True})

    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha256(dol_path),
                          "research/app_heap_candidates.cpp": sha256(source),
                          "tools/verify_app_reset_heap.py": sha256(Path(__file__)),
                          "build/research/app_heap_verification.ld": sha256(script)},
        "elf_path": "build/research/app_heap_candidates.elf", "elf_sha256": sha256(elf),
        "object_path": "build/research/app_heap_candidates.o", "object_sha256": sha256(obj),
        "per_function": {TARGET: len(cases)}, "per_function_addresses": {TARGET: ADDRESS},
        "cases": cases,
        "dependency_doubles": {n: {"address": f"0x{a:08X}", "behavior": f"records {argc} argument(s) and returns"}
                               for n, (a, argc) in DEPENDENCIES.items()},
        "compile_command": cc, "link_command": ld, "tool_versions": versions,
        "scope": "APP_ResetMemHeap sequence, heap cursor reset, dependency order/arguments and stack restoration. Renderer hooks and special-effects initialization are explicit return-only doubles; their internals are outside scope.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
