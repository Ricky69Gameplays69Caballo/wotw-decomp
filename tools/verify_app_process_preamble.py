"""Compare the recovered APP_Process common frame prefix with the pristine DOL."""
import hashlib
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

NAME, ORIGINAL_ENTRY, PREFIX_END = "APP_ProcessFramePreamble__Fv", 0x8000D8D4, 0x8000D95C
REPORT = ROOT / "build/research/app-process-preamble-verification.json"
SERVICES = {"func_80008BA0": (0x80008BA0, 1), "func_80009234": (0x80009234, 1),
            "InformNewGameFrame__13CEventManager": (0x8000371C, 1),
            "TIME_UpdateGameFrameCounter__Fv": (0x80029F08, 0)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    src, obj, elf, script = (ROOT / "research/app_process_candidates.cpp",
                             out / "app_process_candidates.o", out / "app_process_preamble.elf",
                             out / "app_process_preamble.ld")
    script.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n" +
                      "\n".join(f"PROVIDE({name} = 0x{addr:08X});" for name, (addr, _) in SERVICES.items()) + "\n",
                      encoding="utf-8")
    env = os.environ.copy()
    for key, directory in (("ZIG_GLOBAL_CACHE_DIR", "app-process-zig-global-cache"),
                           ("ZIG_LOCAL_CACHE_DIR", "app-process-zig-local-cache")):
        path = ROOT / "build" / directory
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    cc = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
          "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off",
          "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT),
          "-I", str(ROOT / "include"), "-c", str(src), "-o", str(obj)]
    ld = [str(linker), "-m", "elf32ppc", "-T", str(script), "--unresolved-symbols=ignore-all", str(obj), "-o", str(elf)]
    subprocess.run(cc, cwd=ROOT, env=env, check=True)
    subprocess.run(ld, cwd=ROOT, check=True)
    return src, obj, elf, script, cc, ld


def initialize(machine, name, is_original, initial):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    for addr, value in initial.items():
        cpu.mem_write(addr, value)
    trace = []
    for service, (addr, argc) in SERVICES.items():
        cpu.mem_write(addr, struct.pack(">I", 0x4E800020))
        def hook(uc, pc, size, user, label=service, target=addr, n=argc):
            if pc == target:
                trace.append((label, tuple(uc.reg_read(UC_PPC_REG_3 + i) for i in range(n))))
        cpu.hook_add(UC_HOOK_CODE, hook)
    if is_original:
        def stop_at_join(uc, pc, size, user):
            if pc == PREFIX_END:
                uc.emu_stop()
        cpu.hook_add(UC_HOOK_CODE, stop_at_join)
        start = ORIGINAL_ENTRY
    else:
        start = machine.symbols[name]
    cpu.ctl_flush_tb()
    cpu.emu_start(start, STOP, count=100000)
    expected_pc = PREFIX_END if is_original else STOP
    if cpu.reg_read(UC_PPC_REG_PC) != expected_pc:
        raise AssertionError(f"{name} stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}, expected {expected_pc:#x}")
    return trace


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    src, obj, elf, script, cc, ld = build()
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    cases = []
    for mask in (0, 1, 0x100, 0x00FFFF00, 0x01000000, 0xFFFFFFFF):
        for state0, state1 in ((3, 0), (3, 3)):
            game = 0x80100000
            initial = {0x801A5B44: struct.pack(">I", game),
                       0x800FC1F0: struct.pack(">I", 0x12345678),
                       0x800FC218: struct.pack(">I", 0x87654321),
                       game + 0x2D884: struct.pack(">I", 0x80120000),
                       game + 0x500: struct.pack(">I", mask),
                       0x80194BB8: bytes((state0, state1))}
            original = PowerPCMachine(dol, {NAME: (ORIGINAL_ENTRY, None)})
            candidate = PowerPCMachine(dol, {NAME: (ORIGINAL_ENTRY, None)}, elf=elf)
            a = initialize(original, NAME, True, initial)
            b = initialize(candidate, NAME, False, initial)
            state = (bytes(original.cpu.mem_read(0x80194BB8, 2)), bytes(candidate.cpu.mem_read(0x80194BB8, 2)))
            if a != b or state[0] != state[1]:
                raise AssertionError(f"mask={mask:#x}, states={state0}/{state1}: {a!r} != {b!r}; {state!r}")
            expected_counter = mask & 0x00FFFF00 == 0
            counter_calls = sum(name == "TIME_UpdateGameFrameCounter__Fv" for name, _ in a)
            if counter_calls != int(expected_counter):
                raise AssertionError(f"unexpected counter gate for mask {mask:#x}: {a!r}")
            for machine in (original, candidate):
                machine.cpu.reg_write(UC_PPC_REG_1, STACK)
            cases.append({"pause_mask": f"0x{mask:08X}", "state_bytes_before": [state0, state1],
                          "state_bytes_after": list(state[0]), "service_trace": [[n, [f"0x{x:08X}" for x in args]] for n, args in a],
                          "counter_updated": expected_counter})
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "source_sha256": {"baserom.dol": sha(dol_path), "research/app_process_candidates.cpp": sha(src),
                                "tools/verify_app_process_preamble.py": sha(Path(__file__)),
                                "build/research/app_process_preamble.ld": sha(script)},
              "elf_path": "build/research/app_process_preamble.elf", "elf_sha256": sha(elf),
              "object_path": "build/research/app_process_candidates.o", "object_sha256": sha(obj),
              "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ORIGINAL_ENTRY},
              "cases": cases, "compile_command": cc, "link_command": ld,
              "scope": "Differential verification of common frame services, the 0x00FFFF00 pause/loading mask gate, state-byte synchronization, call arguments/order and reaching the state-dispatch join. The rest of APP_Process remains assembly and receives no recovery credit from this report."}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
