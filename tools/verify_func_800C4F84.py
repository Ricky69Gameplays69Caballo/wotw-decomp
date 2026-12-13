"""Verify byte extraction, stack-packet construction and return forwarding."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_LR, UC_PPC_REG_MSR)

NAME, ADDRESS, TARGET = "func_800C4F84", 0x800C4F84, 0x800CCF84

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c4f84-global"), ("ZIG_LOCAL_CACHE_DIR", "c4f84-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C4F84_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C4F84.o", ROOT / "build/research/func_800C4F84.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C4F84.ld"),
        "--gc-sections", "-u", NAME, f"--defsym=func_800CCF84={TARGET:#x}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, first, encoded, return_value):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    cpu = machine.cpu
    high, low = (return_value >> 16) & 0xFFFF, return_value & 0xFFFF
    cpu.mem_write(TARGET, (0x3C600000 | high).to_bytes(4, "big") +
        (0x60630000 | low).to_bytes(4, "big") + bytes.fromhex("4e800020"))
    seen = []
    def hook(uc, pc, size, user):
        if pc == TARGET:
            packet_ptr = uc.reg_read(UC_PPC_REG_4)
            packet = bytes(uc.mem_read(packet_ptr, 6))
            seen.append((uc.reg_read(UC_PPC_REG_3), packet))
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, first & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_4, encoded & 0xFFFFFFFF)
    cpu.emu_start(machine.symbols[NAME], STOP, count=1200)
    return cpu.reg_read(UC_PPC_REG_3), seen

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    fixtures = [(0, 0, 0), (1, 0x00000000, 0x12345678), (0xFFFFFFFF, 0x01020304, 0xFFFFFFFF),
                (0x12345678, 0x80ABCDEF, 0x80000000), (0x87654321, 0xFF000000, 0xDEADBEEF),
                (0xA5A5A5A5, 0x7FABCDEF, 0x5A5A5A5A)]
    for first, encoded, result in fixtures:
        original = run(dol, elf, False, first, encoded, result)
        candidate = run(dol, elf, True, first, encoded, result)
        packet = ((encoded >> 24) & 0xFF).to_bytes(2, "big") + b"\0\0\0\0"
        expected = (result & 0xFFFFFFFF, [(first & 0xFFFFFFFF, packet)])
        if original != candidate or candidate != expected:
            raise SystemExit(f"first={first:#x} encoded={encoded:#x}: DOL={original}, C={candidate}, expected={expected}")
    tracked = ["research/func_800C4F84_candidates.cpp", "research/func_800C4F84.ld", "tools/verify_func_800C4F84.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "forwarded first value, exact six-byte big-endian three-halfword packet, and returned target value across six input/result fixtures",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C4F84.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C4F84.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C4F84-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C packet cases for {NAME}")

if __name__ == "__main__":
    main()
