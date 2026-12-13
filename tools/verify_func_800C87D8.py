"""Verify service-table lookup and argument forwarding for the small wrapper."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR)

NAME, ADDRESS, SERVICE = "func_800C87D8", 0x800C87D8, 0x80083524
GLOBAL, SDA_BASE = 0x802594CC, 0x802613A0
OWNER, HANDLE, RETURN = 0x81630000, 0x81631000, 0x89ABCDEF

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c87d8-global"), ("ZIG_LOCAL_CACHE_DIR", "c87d8-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C87D8_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C87D8.o", ROOT / "build/research/func_800C87D8.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C87D8.ld"),
        "--gc-sections", "-u", NAME, f"--defsym=func_80083524={SERVICE:#x}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, args):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    cpu = machine.cpu
    cpu.mem_write(SERVICE, bytes.fromhex("3D6089AB6163CDEF4E800020"))
    cpu.mem_write(GLOBAL, OWNER.to_bytes(4, "big"))
    cpu.mem_write(OWNER, bytes(8) + HANDLE.to_bytes(4, "big"))
    seen = []
    def hook(uc, address, size, user):
        if address == SERVICE:
            seen.append((uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4), uc.reg_read(UC_PPC_REG_5)))
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
    cpu.reg_write(UC_PPC_REG_3, args[0] & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_4, args[1] & 0xFFFFFFFF)
    cpu.emu_start(machine.symbols[NAME], STOP, count=1000)
    return cpu.reg_read(UC_PPC_REG_3), seen

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    fixtures = [(0, 0), (1, 2), (0xFFFFFFFF, 0x80000000), (0x12345678, 0x9ABCDEF0), (0x55AA55AA, 0xAA55AA55)]
    for args in fixtures:
        original, candidate = run(dol, elf, False, args), run(dol, elf, True, args)
        expected = (RETURN, [(HANDLE, args[0] & 0xFFFFFFFF, args[1] & 0xFFFFFFFF)])
        if original != candidate or candidate != expected:
            raise SystemExit(f"args={args}: DOL={original}, C={candidate}, expected={expected}")
    tracked = ["research/func_800C87D8_candidates.cpp", "research/func_800C87D8.ld", "tools/verify_func_800C87D8.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "result plus all three service-call arguments across five register edge-value pairs; SDA-backed owner pointer and service field controlled identically",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C87D8.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C87D8.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C87D8-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C cases for {NAME}")

if __name__ == "__main__":
    main()
