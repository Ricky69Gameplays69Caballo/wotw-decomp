"""Check EXI channel flag reads against the original DOL."""
import hashlib, json, os, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STACK, STOP, load_default_tools
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13,
    UC_PPC_REG_LR, UC_PPC_REG_MSR)

NAME, ADDRESS, TABLE = "func_800904E4", 0x800904E4, 0x801EE120
CASES = [-2, -1, 0, 1, 2, 3, 7]

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "904e4-global"), ("ZIG_LOCAL_CACHE_DIR", "904e4-local")):
        path = ROOT / "build" / folder; path.mkdir(parents=True, exist_ok=True); env[key] = str(path)
    src = ROOT / "research/func_800904E4_candidates.cpp"; obj = ROOT / "build/research/func_800904E4.o"; elf = ROOT / "build/research/func_800904E4.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800904E4.ld"), "--gc-sections", f"-u{NAME}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, channel):
    m = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None, use_original_symbols=candidate); c = m.cpu
    c.mem_write(TABLE - 0x80, bytes(8 * 0x40 + 0x100))
    for i in range(8): c.mem_write(TABLE + i * 0x40 + 0x0C, (0xA5000000 | (i * 0x01010101)).to_bytes(4, "big"))
    for i in range(8): c.mem_write(TABLE - (i + 1) * 0x40 + 0x0C, (0x5A000000 | i).to_bytes(4, "big"))
    for i in range(32): c.reg_write(UC_PPC_REG_0 + i, 0)
    c.reg_write(UC_PPC_REG_1, STACK); c.reg_write(UC_PPC_REG_LR, STOP); c.reg_write(UC_PPC_REG_MSR, 0x2000); c.reg_write(UC_PPC_REG_13, 0x802613A0)
    return m.call(NAME, channel)

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    for channel in CASES:
        original = run(dol, elf, False, channel); candidate = run(dol, elf, True, channel)
        if original != candidate: raise SystemExit(f"channel={channel}: DOL returned {original:#x}, candidate returned {candidate:#x}")
    tracked = ["research/func_800904E4_candidates.cpp", "research/func_800904E4.ld", "tools/verify_func_800904E4.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(CASES), "calls_compared": {NAME: len(CASES)}, "per_function_addresses": {NAME: ADDRESS}, "comparison": "returned channel-relative EXI flags matched for valid channels and adjacent signed index edge cases", "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked}, "elf_path": "build/research/func_800904E4.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800904E4.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800904E4-verification.json").write_text(json.dumps(report, indent=2) + "\n"); print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__ == "__main__": main()
