"""Differentially verify three conditional engine-handle dispatch wrappers."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_LR, UC_PPC_REG_MSR)

FUNCTIONS = [("func_800C6F38", 0x800C6F38), ("func_800C6F80", 0x800C6F80), ("func_800C7088", 0x800C7088)]
INIT, DISPATCH, READY = 0x800C6EA4, 0x800897C8, 0x80189DE8

def build_all():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "handle-dispatch-global"), ("ZIG_LOCAL_CACHE_DIR", "handle-dispatch-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/engine_handle_dispatch_candidates.cpp"
    obj = ROOT / "build/research/engine_handle_dispatch_candidates.o"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-ffunction-sections", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off",
        "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT),
        "-I", str(ROOT / "include"), "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    elfs = {}
    for name, address in FUNCTIONS:
        script = ROOT / "build/research" / (name + "_handle_dispatch.ld")
        elf = ROOT / "build/research" / (name + "_handle_dispatch.elf")
        script.write_text(f"SECTIONS {{ /DISCARD/ : {{ *(.eh_frame*) }} . = {address:#x}; .text : {{ *(.text.{name}) }} }}\n", encoding="utf-8")
        subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(script), "--gc-sections", "-u", name,
            f"--defsym=func_800C6EA4={INIT:#x}", f"--defsym=func_800897C8={DISPATCH:#x}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
        elfs[name] = (elf, script)
    return elfs

def run(dol, elf, name, address, candidate, ready, handle):
    machine = PowerPCMachine(dol, {name: (address, None)}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    cpu = machine.cpu
    cpu.mem_write(READY, ready.to_bytes(4, "big"))
    cpu.mem_write(INIT, bytes.fromhex("4e800020"))
    cpu.mem_write(DISPATCH, bytes.fromhex("4e800020"))
    calls = []
    def hook(uc, pc, size, user):
        if pc == INIT:
            calls.append(("init",))
        elif pc == DISPATCH:
            calls.append(("dispatch", uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4)))
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, handle)
    cpu.emu_start(machine.symbols[name], STOP, count=1500)
    return calls

def main():
    elfs, dol = build_all(), Dol(ROOT / "baserom.dol")
    readies, handles = [0, 1, 0xFFFFFFFF], [0, 0x81630000, 0x12345678]
    total = 0
    for name, address in FUNCTIONS:
        elf = elfs[name][0]
        for ready in readies:
            for handle in handles:
                original = run(dol, elf, name, address, False, ready, handle)
                candidate = run(dol, elf, name, address, True, ready, handle)
                expected = ([ ("init",) ] if ready == 0 else []) + [("dispatch", 0, handle)]
                if original != candidate or candidate != expected:
                    raise SystemExit(f"{name} ready={ready:#x} handle={handle:#x}: DOL={original}, C={candidate}, expected={expected}")
                total += 1
    tracked = ["research/engine_handle_dispatch_candidates.cpp", "tools/verify_engine_handle_dispatch.py", "tools/ppc_harness.py", "tools/dol.py"]
    elf_hashes = {f"build/research/{elf.name}": hashlib.sha256(elf.read_bytes()).hexdigest() for elf, _ in elfs.values()}
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": "engine_handle_dispatch",
        "cases": total, "calls_compared": {name: 9 for name, _ in FUNCTIONS},
        "per_function_addresses": {name: address for name, address in FUNCTIONS},
        "comparison": "for each of three 72-byte wrappers, verified conditional init and dispatch order/arguments across both readiness branches and three handles",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_sha256_by_path": elf_hashes}
    (ROOT / "build/research/engine-handle-dispatch-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {total} DOL-vs-C cases across three engine handle wrappers")

if __name__ == "__main__":
    main()
