"""Verify three heap and resource callback wrappers against the pristine DOL."""
import hashlib, json, os, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

FUNCTIONS = {"func_800C6FF0": 0x800C6FF0, "func_800C7018": 0x800C7018,
             "func_800C7060": 0x800C7060}
HELPERS = {0x800898C4, 0x800897C8, 0x800C6EA4}
ARG = 0x816A1000

def build(name):
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c6ff0-global"), ("ZIG_LOCAL_CACHE_DIR", "c6ff0-local")):
        path = ROOT / "build" / folder; path.mkdir(parents=True, exist_ok=True); env[key] = str(path)
    src, obj, elf = ROOT / "research/func_800C6FF0_candidates.cpp", ROOT / "build/research/func_800C6FF0.o", ROOT / f"build/research/{name}.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    defs = [f"--defsym=func_800898C4=0x800898c4", f"--defsym=func_800897C8=0x800897c8", f"--defsym=func_800C6EA4=0x800c6ea4"]
    script = ROOT / f"build/research/{name}.ld"
    script.write_text("SECTIONS { /DISCARD/ : { *(.eh_frame*) } .text " + f"{FUNCTIONS[name]:#x}" + " : { *(" + f".text.{name}" + ") } }\n")
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(script), "--gc-sections", f"-u{name}", *defs, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, name, candidate, initialized, arg):
    address = FUNCTIONS[name]
    symbols = {key: (value, "gpr") for key, value in FUNCTIONS.items()}
    m = PowerPCMachine(dol, symbols, elf=elf if candidate else None, use_original_symbols=candidate)
    c = m.cpu; c.mem_write(ARG, arg.to_bytes(4, "big")); c.mem_write(0x80189DE8, initialized.to_bytes(4, "big"))
    calls = []
    def hook(uc, pc, size, user):
        if pc in HELPERS:
            calls.append((pc, uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4)))
            if pc != 0x800C6EA4: uc.reg_write(UC_PPC_REG_3, 0x12345678)
            uc.reg_write(UC_PPC_REG_PC, uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE, hook)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i, 0)
    c.reg_write(UC_PPC_REG_1, STACK); c.reg_write(UC_PPC_REG_LR, STOP); c.reg_write(UC_PPC_REG_MSR, 0x2000); c.reg_write(UC_PPC_REG_13, 0x802613A0)
    c.reg_write(UC_PPC_REG_3, ARG)
    c.emu_start(m.symbols[name], STOP, count=3000)
    return calls, tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14, 32)), c.reg_read(UC_PPC_REG_1)

def main():
    dol = Dol(ROOT / "baserom.dol"); cases = 0; elf_hashes = {}
    for name in FUNCTIONS:
        elf = build(name); elf_hashes[f"build/research/{name}.elf"] = hashlib.sha256(elf.read_bytes()).hexdigest()
        states = [(1, 0x81701000)] if name == "func_800C7018" else [(0, 0x81701000), (0x1234, 0x81802000)]
        for initialized, arg in states:
            original = run(dol, elf, name, False, initialized, arg)
            candidate = run(dol, elf, name, True, initialized, arg)
            if original != candidate: raise SystemExit(f"{name} initialized={initialized:#x} arg={arg:#x}: DOL={original}, C={candidate}")
            cases += 1
    tracked = ["research/func_800C6FF0_candidates.cpp", "research/func_800C6FF0.ld", "tools/verify_func_800C6FF0.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status":"passed", "dol_sha1":dol.sha1, "suite":"func_800C6FF0_group", "cases":cases,
        "calls_compared":{name: (1 if name == "func_800C7018" else 2) for name in FUNCTIONS},
        "per_function_addresses":FUNCTIONS, "comparison":"heap-free wrappers and conditional resource callback initialization matched helper calls, preserved registers and stack across all fixtures",
        "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},
        "elf_sha256_by_path":elf_hashes}
    (ROOT/"build/research/func-800C6FF0-verification.json").write_text(json.dumps(report, indent=2)+"\n")
    print(f"PASS: {cases} DOL comparisons across {len(FUNCTIONS)} wrappers")

if __name__ == "__main__": main()
