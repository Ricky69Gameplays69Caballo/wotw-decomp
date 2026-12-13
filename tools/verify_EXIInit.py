"""Differential tests for EXIInit hardware, handler, and detection initialization."""
import hashlib, json, os, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME, ADDRESS = "EXIInit", 0x80090140
MASK, SET_HANDLER, QUERY = 0x8008B428, 0x8008B0AC, 0x80090524
SELECT_PROBE, POST_INIT, REGISTER_VERSION = 0x8008F6E4, 0x80090A60, 0x80088F94
REGS, TABLE = 0xCC006800, 0x801EE120
CASES = [(boot, ext, q0, q1) for boot in (0, 1) for ext in (0, 0x12345678) for q0 in (0, 0x07000000, 0x07010000) for q1 in (0, 0x07000000, 0x07010000)]

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "exiinit-global"), ("ZIG_LOCAL_CACHE_DIR", "exiinit-local")):
        path = ROOT / "build" / folder; path.mkdir(parents=True, exist_ok=True); env[key] = str(path)
    src = ROOT / "research/EXIInit_candidates.cpp"; obj = ROOT / "build/research/EXIInit.o"; elf = ROOT / "build/research/EXIInit.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    defs = [f"--defsym=__OSMaskInterrupts={MASK:#x}", f"--defsym=__OSSetInterruptHandler={SET_HANDLER:#x}", f"--defsym=func_80090524={QUERY:#x}", f"--defsym=func_80090A60={POST_INIT:#x}", f"--defsym=func_8008F6E4={SELECT_PROBE:#x}", f"--defsym=OSRegisterVersion={REGISTER_VERSION:#x}"]
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/EXIInit.ld"), "--gc-sections", f"-u{NAME}", *defs, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, case):
    boot, ext, q0, q1 = case
    m = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None, use_original_symbols=candidate); c = m.cpu
    c.mem_map(0xCC000000, 0x10000)
    c.mem_write(REGS, bytes(0x40)); c.mem_write(TABLE, bytes(8 * 0x40))
    c.mem_write(0x802599D0, boot.to_bytes(4, "big")); c.mem_write(0x80259A68, ext.to_bytes(4, "big"))
    version = 0x80300000; c.mem_write(version, b"EXI test version\0"); c.mem_write(0x80259500, version.to_bytes(4, "big"))
    # A nonzero ext value is an address in this API; point it at a valid fixture.
    if ext: c.mem_write(0x80259A68, version.to_bytes(4, "big"))
    calls = []
    def hook(uc, pc, size, user):
        if pc == MASK:
            calls.append(("mask", uc.reg_read(UC_PPC_REG_3))); uc.reg_write(UC_PPC_REG_3, 0); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif pc == SET_HANDLER:
            calls.append(("handler", uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4))); uc.reg_write(UC_PPC_REG_3, 0); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif pc == QUERY:
            ch, dev, out = (uc.reg_read(r) for r in (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5)); calls.append(("query", ch, dev, "global" if out == 0x80259A68 else "output-buffer"))
            if ch == 0 and dev == 2:
                value, result = bytes(uc.mem_read(0x80259A68, 4)), int(ext != 0)
            elif ch == 0:
                value, result = q0.to_bytes(4, "big"), int(q0 != 0)
            else:
                value, result = q1.to_bytes(4, "big"), int(q1 != 0)
            if out:
                try: uc.mem_write(out, value)
                except Exception as error: raise RuntimeError(f"bad query output pointer {out:#x} in {case}") from error
            uc.reg_write(UC_PPC_REG_3, result); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif pc == POST_INIT:
            calls.append(("post-init", uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4))); uc.reg_write(UC_PPC_REG_3, 0); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif pc == SELECT_PROBE:
            calls.append(("select-probe", uc.reg_read(UC_PPC_REG_3))); uc.reg_write(UC_PPC_REG_3, 1); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
        elif pc == REGISTER_VERSION:
            calls.append(("version", uc.reg_read(UC_PPC_REG_3))); uc.reg_write(UC_PPC_REG_3, 0); uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE, hook)
    for i in range(32): c.reg_write(UC_PPC_REG_0 + i, 0)
    c.reg_write(UC_PPC_REG_1, STACK); c.reg_write(UC_PPC_REG_LR, STOP); c.reg_write(UC_PPC_REG_MSR, 0x2000); c.reg_write(UC_PPC_REG_13, 0x802613A0)
    c.emu_start(m.symbols[NAME], STOP, count=100000)
    return calls, bytes(c.mem_read(REGS, 0x40)), bytes(c.mem_read(TABLE, 8 * 0x40)), bytes(c.mem_read(0x800030C0, 8)), c.reg_read(UC_PPC_REG_1)

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    for case in CASES:
        original = run(dol, elf, False, case); candidate = run(dol, elf, True, case)
        if original != candidate: raise SystemExit(f"input={case}: DOL and candidate differ\nDOL={original}\nC={candidate}")
    tracked = ["research/EXIInit_candidates.cpp", "research/EXIInit.ld", "tools/verify_EXIInit.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(CASES), "calls_compared": {NAME: len(CASES)}, "per_function_addresses": {NAME: ADDRESS}, "comparison": "MMIO initialization, interrupt handler addresses and order, device-query arguments/results, probe calls, post-init callbacks, version registration, and stack matched across 36 boot/device-detection configurations", "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked}, "elf_path": "build/research/EXIInit.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/EXIInit.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/EXIInit-verification.json").write_text(json.dumps(report, indent=2) + "\n"); print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__ == "__main__": main()
