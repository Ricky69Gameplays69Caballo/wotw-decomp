"""Verify callback registration and initialization-guard dispatch."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS, INITIALIZE = "func_800C70D0", 0x800C70D0, 0x800C6EA4
CALLBACK_GLOBALS = (0x80259870, 0x80259874)
CALLBACKS = (0x800C7018, 0x800C7060)

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c70d0-global"), ("ZIG_LOCAL_CACHE_DIR", "c70d0-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C70D0_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C70D0.o", ROOT / "build/research/func_800C70D0.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C70D0.ld"),
        "--gc-sections", "-u", NAME, f"--defsym=func_800C6EA4={INITIALIZE:#x}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    cpu = machine.cpu
    cpu.mem_write(INITIALIZE, bytes.fromhex("4e800020"))
    calls = []
    def hook(uc, pc, size, user):
        if pc == INITIALIZE:
            calls.append(pc)
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.emu_start(machine.symbols[NAME], STOP, count=1000)
    globals_after = tuple(int.from_bytes(cpu.mem_read(address, 4), "big") for address in CALLBACK_GLOBALS)
    return globals_after, calls

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    original, candidate = run(dol, elf, False), run(dol, elf, True)
    expected = (CALLBACKS, [INITIALIZE])
    if original != candidate or candidate != expected:
        raise SystemExit(f"DOL={original}, C={candidate}, expected={expected}")
    tracked = ["research/func_800C70D0_candidates.cpp", "research/func_800C70D0.ld", "tools/verify_func_800C70D0.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": 1,
        "calls_compared": {NAME: 1}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "both registered callback pointers and the single initialization-guard call were compared against the pristine DOL",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C70D0.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C70D0.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C70D0-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: callback globals and initialization call for {NAME}")

if __name__ == "__main__":
    main()
