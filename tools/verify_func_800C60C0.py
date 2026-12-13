"""Verify stream descriptor setup against the original DOL."""
import hashlib
import json
import os
import struct
import subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS = "func_800C60C0", 0x800C60C0
LOGGER, TRAMPOLINE = 0x800C0460, 0x81F00000
SDA_BASE, DESC = 0x802613A0, 0x8020921C
GLOBAL_A, GLOBAL_B = 0x80259734, 0x80259738

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c60c0-global"), ("ZIG_LOCAL_CACHE_DIR", "c60c0-local")):
        p = ROOT / "build" / folder; p.mkdir(parents=True, exist_ok=True); env[key] = str(p)
    src = ROOT / "research/func_800C60C0_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C60C0.o", ROOT / "build/research/func_800C60C0.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C60C0.ld"),
        "--gc-sections", "-u", NAME, f"--defsym=func_800C0460={LOGGER:#x}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, arena_base, global_buffer, parameter):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None, use_original_symbols=candidate)
    cpu = machine.cpu
    cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
    cpu.mem_write(GLOBAL_A, arena_base.to_bytes(4, "big")); cpu.mem_write(GLOBAL_B, global_buffer.to_bytes(4, "big"))
    cpu.mem_write(DESC, bytes((i * 73 + 0x35) & 0xFF for i in range(0xF0)))
    cpu.mem_write(LOGGER, bytes.fromhex("4e800020"))
    cpu.mem_write(TRAMPOLINE, bytes.fromhex("4e800020"))
    displacement = TRAMPOLINE - LOGGER
    cpu.mem_write(LOGGER, (0x48000000 | (displacement & 0x03FFFFFC)).to_bytes(4, "big"))
    calls = []
    def hook(uc, pc, size, user):
        if pc == LOGGER: calls.append((uc.reg_read(UC_PPC_REG_0 + 3), uc.reg_read(UC_PPC_REG_0 + 4)))
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32): cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK); cpu.reg_write(UC_PPC_REG_LR, STOP); cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
    cpu.reg_write(UC_PPC_REG_0 + 3, parameter)
    cpu.emu_start(machine.symbols[NAME], STOP, count=5000)
    return bytes(cpu.mem_read(DESC, 0xF0)), calls, tuple(cpu.reg_read(UC_PPC_REG_0 + r) for r in range(14, 32)), cpu.reg_read(UC_PPC_REG_1)

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    cases = [(0x81000000, 0x81200000, 0x20000), (0x80F12340, 0x81100000, 0x30000), (0x81300000, 0x80F00000, 0x40000)]
    for arena, buffer, parameter in cases:
        original = run(dol, elf, False, arena, buffer, parameter)
        candidate = run(dol, elf, True, arena, buffer, parameter)
        expected = [(0x800F9A98, arena), (0x800F9AB0, buffer),
                    (0x800F9AC8, (buffer + parameter - 0x20000) & 0xFFFFFFFF),
                    (0x800F9AE8, (buffer + parameter - 0x20000 + 0x8000) & 0xFFFFFFFF)]
        if original != candidate or candidate[1] != expected or candidate[2] != (0,) * 18 or candidate[3] != STACK:
            raise SystemExit(f"arena={arena:#x} buffer={buffer:#x} parameter={parameter:#x}: DOL={original}, C={candidate}, expected_calls={expected}")
    tracked = ["research/func_800C60C0_candidates.cpp", "research/func_800C60C0.ld", "tools/verify_func_800C60C0.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(cases),
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "complete 0xF0 descriptor post-state, all four diagnostic call arguments/order, callee-saved GPRs and restored stack compared in three DOL-versus-C fixtures",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C60C0.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C60C0.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C60C0-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(cases)} complete descriptor/call-trace comparisons for {NAME}")

if __name__ == "__main__": main()
