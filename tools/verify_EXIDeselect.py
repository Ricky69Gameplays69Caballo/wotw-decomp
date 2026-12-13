"""Differentially verify EXIDeselect against the original DOL."""
import hashlib, json, os, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME, ADDRESS = "EXIDeselect", 0x8008FC80
PROBE, DISABLE, RESTORE, UNMASK = 0x8008F6E4, 0x8008B060, 0x8008B088, 0x8008B4B0
TABLE, MMIO = 0x801EE120, 0xCC006800
CASES = [(ch, flags, reg, probe) for ch in (0, 1, 2, 3) for flags in (0, 4, 8, 12, 20, 0xFFFFFFFF) for reg, probe in ((0x12345678, 0), (0x123456F8, 0), (0x123456F8, 1))]

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "exideselect-global"), ("ZIG_LOCAL_CACHE_DIR", "exideselect-local")):
        path = ROOT / "build" / folder; path.mkdir(parents=True, exist_ok=True); env[key] = str(path)
    src = ROOT / "research/EXIDeselect_candidates.cpp"; obj = ROOT / "build/research/EXIDeselect.o"; elf = ROOT / "build/research/EXIDeselect.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    defs = [f"--defsym=OSDisableInterrupts={DISABLE:#x}", f"--defsym=OSRestoreInterrupts={RESTORE:#x}", f"--defsym=__OSUnmaskInterrupts={UNMASK:#x}", f"--defsym=func_8008F6E4={PROBE:#x}"]
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/EXIDeselect.ld"), "--gc-sections", f"-u{NAME}", *defs, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, case):
    channel, flags, initial_reg, probe_value = case
    m = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None, use_original_symbols=candidate); c = m.cpu
    c.mem_map(0xCC000000, 0x10000); c.mem_write(TABLE, bytes(8 * 0x40))
    entry = TABLE + channel * 0x40; c.mem_write(entry + 0x0C, flags.to_bytes(4, "big")); reg = MMIO + channel * 0x14
    c.mem_write(reg, initial_reg.to_bytes(4, "big")); calls = []
    def hook(uc, pc, size, user):
        if pc == PROBE:
            calls.append(("probe", uc.reg_read(UC_PPC_REG_3))); uc.reg_write(UC_PPC_REG_3, probe_value); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif pc == DISABLE:
            calls.append(("disable",)); uc.reg_write(UC_PPC_REG_3, 0x55); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif pc == RESTORE:
            calls.append(("restore", uc.reg_read(UC_PPC_REG_3))); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif pc == UNMASK:
            calls.append(("unmask", uc.reg_read(UC_PPC_REG_3))); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE, hook)
    for i in range(32): c.reg_write(UC_PPC_REG_0 + i, 0)
    c.reg_write(UC_PPC_REG_1, STACK); c.reg_write(UC_PPC_REG_LR, STOP); c.reg_write(UC_PPC_REG_MSR, 0x2000); c.reg_write(UC_PPC_REG_13, 0x802613A0)
    result = m.call(NAME, channel)
    return result, calls, bytes(c.mem_read(TABLE, 8 * 0x40)), bytes(c.mem_read(reg, 4)), c.reg_read(UC_PPC_REG_1)

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    for case in CASES:
        original = run(dol, elf, False, case); candidate = run(dol, elf, True, case)
        if original != candidate: raise SystemExit(f"input={case}: DOL and candidate differ\nDOL={original}\nC={candidate}")
    tracked = ["research/EXIDeselect_candidates.cpp", "research/EXIDeselect.ld", "tools/verify_EXIDeselect.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(CASES), "calls_compared": {NAME: len(CASES)}, "per_function_addresses": {NAME: ADDRESS}, "comparison": "return, interrupt and availability probe traces, EXI device flags, MMIO register and stack matched for active/inactive locks, interrupt state, device-detect status and channel-specific masks", "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked}, "elf_path": "build/research/EXIDeselect.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/EXIDeselect.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/EXIDeselect-verification.json").write_text(json.dumps(report, indent=2) + "\n"); print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__ == "__main__": main()
