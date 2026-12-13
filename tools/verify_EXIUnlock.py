"""Differentially verify EXIUnlock against the original DOL."""
import hashlib, json, os, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME, ADDRESS = "EXIUnlock", 0x80090408
DISABLE, RESTORE, MASK, UNMASK, COPY = 0x8008B060, 0x8008B088, 0x8008B428, 0x8008B4B0, 0x800C9264
EXI_HELPER = 0x8008EEF8
CALLBACK = 0x81FFFE00
TABLE = 0x801EE120
CASES = [(ch, flags, count) for ch in (0, 1, 2, 3) for flags in (0, 4, 8, 16, 24, 0xFFFFFFFF) for count in (0, 1, 2, 4)]

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "exiunlock-global"), ("ZIG_LOCAL_CACHE_DIR", "exiunlock-local")):
        path = ROOT / "build" / folder; path.mkdir(parents=True, exist_ok=True); env[key] = str(path)
    src = ROOT / "research/EXIUnlock_candidates.cpp"; obj = ROOT / "build/research/EXIUnlock.o"; elf = ROOT / "build/research/EXIUnlock.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    defs = [f"--defsym=OSDisableInterrupts={DISABLE:#x}", f"--defsym=OSRestoreInterrupts={RESTORE:#x}", f"--defsym=func_8008EEF8={0x8008EEF8:#x}", f"--defsym=func_800C9264={COPY:#x}"]
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/EXIUnlock.ld"), "--gc-sections", f"-u{NAME}", *defs, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, case):
    channel, flags, count = case
    m = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None, use_original_symbols=candidate); c = m.cpu
    c.mem_write(TABLE, bytes(8 * 0x40)); dev = TABLE + channel * 0x40
    c.mem_write(dev + 0x0C, flags.to_bytes(4, "big")); c.mem_write(dev + 0x24, count.to_bytes(4, "big")); c.mem_write(dev + 0x2C, CALLBACK.to_bytes(4, "big"))
    for i in range(32): c.mem_write(dev + 0x30 + i * 4, (0xA0B00000 + i).to_bytes(4, "big"))
    calls = []
    def hook(uc, pc, size, user):
        if pc in (DISABLE, RESTORE, MASK, UNMASK):
            kind = {DISABLE: "disable", RESTORE: "restore", MASK: "mask", UNMASK: "unmask"}[pc]
            calls.append((kind,) if pc == DISABLE else (kind, uc.reg_read(UC_PPC_REG_3)))
            if pc == DISABLE: uc.reg_write(UC_PPC_REG_3, 0x55)
            uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif pc == COPY:
            dst, src, size_bytes = (uc.reg_read(r) for r in (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5))
            calls.append(("copy", dst, src, size_bytes)); uc.mem_write(dst, bytes(uc.mem_read(src, size_bytes))); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif pc == EXI_HELPER:
            calls.append(("exi-helper", uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4))); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif pc == CALLBACK:
            calls.append(("callback", uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4))); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE, hook)
    for i in range(32): c.reg_write(UC_PPC_REG_0 + i, 0)
    c.reg_write(UC_PPC_REG_1, STACK); c.reg_write(UC_PPC_REG_LR, STOP); c.reg_write(UC_PPC_REG_MSR, 0x2000); c.reg_write(UC_PPC_REG_13, 0x802613A0)
    result = m.call(NAME, channel)
    return result, calls, bytes(c.mem_read(dev, 0x40)), c.reg_read(UC_PPC_REG_1)

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    for case in CASES:
        original = run(dol, elf, False, case); candidate = run(dol, elf, True, case)
        if original != candidate: raise SystemExit(f"input={case}: DOL and candidate differ\nDOL={original}\nC={candidate}")
    tracked = ["research/EXIUnlock_candidates.cpp", "research/EXIUnlock.ld", "tools/verify_EXIUnlock.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(CASES), "calls_compared": {NAME: len(CASES)}, "per_function_addresses": {NAME: ADDRESS}, "comparison": "return, interrupt calls, EXI table queue updates, queue compaction, callback dispatch and stack matched for 96 lock/channel/queue states", "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked}, "elf_path": "build/research/EXIUnlock.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/EXIUnlock.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/EXIUnlock-verification.json").write_text(json.dumps(report, indent=2) + "\n"); print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__ == "__main__": main()
