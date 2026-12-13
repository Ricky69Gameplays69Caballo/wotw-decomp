"""Differentially verify cold-start heap initialization and warm-start guard."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_LR, UC_PPC_REG_MSR)

NAME, ADDRESS, INITIALIZED = "func_800C6EA4", 0x800C6EA4, 0x80189DE8
ARENA_LO, ARENA_HI, ALLOC_LO, HEAP_ID = 0x80000013, 0x81001234, 0x80001003, 7
SERVICES = [
    ("OSInit", 0x80088788, 0, None),
    ("VIInit", 0x800975E8, 0, None),
    ("PADInit", 0x80099AD4, 0, None),
    ("DVDInit", 0x800932B0, 0, None),
    ("OSGetArenaLo", 0x80089A34, 0, ARENA_LO),
    ("OSGetArenaHi", 0x80089A2C, 0, ARENA_HI),
    ("OSInitAlloc", 0x80089950, 3, ALLOC_LO),
    ("OSSetArenaLo", 0x80089A44, 1, None),
    ("OSCreateHeap", 0x800899C0, 2, HEAP_ID),
    ("OSSetCurrentHeap", 0x80089940, 1, None),
]

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c6ea4-global"), ("ZIG_LOCAL_CACHE_DIR", "c6ea4-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C6EA4_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C6EA4.o", ROOT / "build/research/func_800C6EA4.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    args = [str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C6EA4.ld"), "--gc-sections", "-u", NAME]
    args.extend(f"--defsym={name}={address:#x}" for name, address, _, _ in SERVICES)
    args.extend([str(obj), "-o", str(elf)])
    subprocess.run(args, cwd=ROOT, check=True)
    return elf

def branch_to(address, trampoline):
    displacement = trampoline - address
    if displacement < -0x2000000 or displacement >= 0x2000000 or displacement & 3:
        raise ValueError("service trampoline outside PPC branch range")
    return (0x48000000 | (displacement & 0x03FFFFFC)).to_bytes(4, "big")

def run(dol, elf, candidate, initial_state):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    cpu = machine.cpu
    cpu.mem_write(INITIALIZED, initial_state.to_bytes(4, "big"))
    for i, (_, address, _, result) in enumerate(SERVICES):
        trampoline = 0x81F00000 + i * 0x20
        cpu.mem_write(address, branch_to(address, trampoline))
        if result is None:
            code = bytes.fromhex("4e800020")
        else:
            high, low = (result >> 16) & 0xFFFF, result & 0xFFFF
            code = (0x3C600000 | high).to_bytes(4, "big") + (0x60630000 | low).to_bytes(4, "big") + bytes.fromhex("4e800020")
        cpu.mem_write(trampoline, code)
    calls = []
    def hook(uc, pc, size, user):
        for _, address, arg_count, _ in SERVICES:
            if pc == address:
                regs = [uc.reg_read(UC_PPC_REG_3 + i) for i in range(arg_count)]
                calls.append((pc, tuple(regs)))
                break
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.emu_start(machine.symbols[NAME], STOP, count=3000)
    return int.from_bytes(cpu.mem_read(INITIALIZED, 4), "big"), calls

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    cold = [
        (0x80088788, ()), (0x800975E8, ()), (0x80099AD4, ()), (0x800932B0, ()),
        (0x80089A34, ()), (0x80089A2C, ()),
        (0x80089950, (ARENA_LO, ARENA_HI, 1)),
        (0x80089A44, (ALLOC_LO,)),
        (0x800899C0, ((ALLOC_LO + 0x1F) & ~0x1F, ARENA_HI & ~0x1F)),
        (0x80089940, (HEAP_ID,)),
        (0x80089A44, (ARENA_HI & ~0x1F,)),
    ]
    fixtures = [(0, (1, cold)), (1, (1, [])), (0xFFFFFFFF, (0xFFFFFFFF, []))]
    for initial_state, expected in fixtures:
        original = run(dol, elf, False, initial_state)
        candidate = run(dol, elf, True, initial_state)
        if original != candidate or candidate != expected:
            raise SystemExit(f"initialized={initial_state:#x}: DOL={original}, C={candidate}, expected={expected}")
    tracked = ["research/func_800C6EA4_candidates.cpp", "research/func_800C6EA4.ld", "tools/verify_func_800C6EA4.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "cold initialization service order/arguments and aligned heap bounds, plus warm-start no-call behavior and guard value",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C6EA4.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C6EA4.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C6EA4-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C bootstrap cases for {NAME}")

if __name__ == "__main__":
    main()
