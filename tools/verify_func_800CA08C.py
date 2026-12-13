"""Differentially verify the ordered subsystem initializer calls."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS = "func_800CA08C", 0x800CA08C
CALLEES = [0x800CA200, 0x800CCA60, 0x800CBDB0, 0x800CA694, 0x800CB15C, 0x800CB8E4]
CALLEE_NAMES = ["func_800CA200", "func_800CCA60", "func_800CBDB0", "func_800CA694", "func_800CB15C", "func_800CB8E4"]

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "ca08c-global"), ("ZIG_LOCAL_CACHE_DIR", "ca08c-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800CA08C_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800CA08C.o", ROOT / "build/research/func_800CA08C.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    args = [str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800CA08C.ld"), "--gc-sections", "-u", NAME]
    args.extend(f"--defsym={name}={address:#x}" for name, address in zip(CALLEE_NAMES, CALLEES))
    args.extend([str(obj), "-o", str(elf)])
    subprocess.run(args, cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, seed):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    cpu = machine.cpu
    for address in CALLEES:
        cpu.mem_write(address, bytes.fromhex("4e800020"))
    calls = []
    def hook(uc, address, size, user):
        if address in CALLEES:
            calls.append(address)
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, seed & 0xFFFFFFFF)
    cpu.emu_start(machine.symbols[NAME], STOP, count=2000)
    return calls

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    seeds = [0, 1, 0x12345678, 0xFFFFFFFF]
    for seed in seeds:
        original = run(dol, elf, False, seed)
        candidate = run(dol, elf, True, seed)
        if original != candidate or candidate != CALLEES:
            raise SystemExit(f"seed={seed:#x}: DOL={[hex(x) for x in original]}, C={[hex(x) for x in candidate]}")
    tracked = ["research/func_800CA08C_candidates.cpp", "research/func_800CA08C.ld", "tools/verify_func_800CA08C.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(seeds),
        "calls_compared": {NAME: len(seeds)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "all six subsystem callees observed in exact order for four initial register seeds; callees stubbed identically",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800CA08C.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800CA08C.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800CA08C-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(seeds)} DOL-vs-C call-sequence cases for {NAME}")

if __name__ == "__main__":
    main()
