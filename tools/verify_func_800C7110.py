"""Differentially verify the two-channel command switch."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_LR, UC_PPC_REG_MSR)

NAME, ADDRESS = "func_800C7110", 0x800C7110
CALLS = {0x800D3F30: "func_800D3F30", 0x800D1C48: "func_800D1C48",
         0x800D1C8C: "func_800D1C8C", 0x800D3F74: "func_800D3F74"}

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c7110-global"), ("ZIG_LOCAL_CACHE_DIR", "c7110-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C7110_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C7110.o", ROOT / "build/research/func_800C7110.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    args = [str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C7110.ld"), "--gc-sections", "-u", NAME]
    args.extend(f"--defsym={name}={address:#x}" for address, name in CALLS.items())
    args.extend([str(obj), "-o", str(elf)])
    subprocess.run(args, cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, args):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, None)}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    cpu = machine.cpu
    for address in CALLS:
        cpu.mem_write(address, bytes.fromhex("4e800020"))
    calls = []
    def hook(uc, pc, size, user):
        if pc in CALLS:
            r3 = uc.reg_read(UC_PPC_REG_3)
            r4 = uc.reg_read(UC_PPC_REG_4) if pc in (0x800D1C8C, 0x800D3F74) else None
            calls.append((pc, r3, r4))
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, args[0] & 0xFFFFFFFF)
    cpu.reg_write(UC_PPC_REG_4, args[1] & 0xFFFFFFFF)
    cpu.emu_start(machine.symbols[NAME], STOP, count=1500)
    return calls

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    fixtures = [(1, 0), (0, 0), (0, 0xFFFE), (1, 0x0000FFFF),
                (0, 0x0000FFFF), (0xFFFFFFFF, 0x0000FFFF), (1, 0xFFFFFFFF)]
    expected_by_case = [[], [], [],
        [(0x800D3F30, 0x8020930C, None), (0x800D1C48, 0x8020930D, None)],
        [(0x800D1C8C, 0x8020930D, 2), (0x800D3F74, 0x8020930C, 2)],
        [(0x800D3F30, 0x8020930C, None), (0x800D1C48, 0x8020930D, None)], []]
    for args, expected in zip(fixtures, expected_by_case):
        original, candidate = run(dol, elf, False, args), run(dol, elf, True, args)
        if original != candidate or candidate != expected:
            raise SystemExit(f"args={args}: DOL={original}, C={candidate}, expected={expected}")
    tracked = ["research/func_800C7110_candidates.cpp", "research/func_800C7110.ld", "tools/verify_func_800C7110.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "complete service-call order and GPR3-GPR5 arguments on ignored, open-primary/secondary and close-secondary/primary paths",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C7110.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C7110.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C7110-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C branch cases for {NAME}")

if __name__ == "__main__":
    main()
