"""Differentially verify the state-save, controller-count and restore wrapper."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS = "func_800C5384", 0x800C5384
CALLEES = [("func_800CCFF8", 0x800CCFF8), ("func_800C5354", 0x800C5354), ("func_800CCFF0", 0x800CCFF0)]

def patch_stub(cpu, address, value, trampoline):
    high, low = (value >> 16) & 0xFFFF, value & 0xFFFF
    displacement = trampoline - address
    if displacement < -0x2000000 or displacement >= 0x2000000 or displacement & 3:
        raise ValueError("callee trampoline is outside the PPC relative branch range")
    cpu.mem_write(address, (0x48000000 | (displacement & 0x03FFFFFC)).to_bytes(4, "big"))
    cpu.mem_write(trampoline, (0x3C600000 | high).to_bytes(4, "big") +
        (0x60630000 | low).to_bytes(4, "big") + bytes.fromhex("4e800020"))

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c5384-global"), ("ZIG_LOCAL_CACHE_DIR", "c5384-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    src = ROOT / "research/func_800C5384_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C5384.o", ROOT / "build/research/func_800C5384.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    args = [str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C5384.ld"), "--gc-sections", "-u", NAME]
    args.extend(f"--defsym={name}={address:#x}" for name, address in CALLEES)
    args.extend([str(obj), "-o", str(elf)])
    subprocess.run(args, cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, values):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    cpu = machine.cpu
    for i, ((_, address), value) in enumerate(zip(CALLEES, values)):
        patch_stub(cpu, address, value, 0x81F00000 + i * 0x20)
    calls = []
    def hook(uc, pc, size, user):
        if pc in [address for _, address in CALLEES]:
            calls.append(pc)
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.emu_start(machine.symbols[NAME], STOP, count=1000)
    return cpu.reg_read(UC_PPC_REG_3), calls

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    fixtures = [(0, 0, 0), (1, 2, 3), (0xFFFFFFFF, 0x80000000, 0x12345678),
                (0x12345678, 0xFFFFFFFF, 0), (0xA5A5A5A5, 0x5A5A5A5A, 0xDEADBEEF)]
    expected_calls = [address for _, address in CALLEES]
    for values in fixtures:
        original = run(dol, elf, False, values)
        candidate = run(dol, elf, True, values)
        expected = (values[0], expected_calls)
        if original != candidate or candidate != expected:
            raise SystemExit(f"returns={values}: DOL={original}, C={candidate}, expected={expected}")
    tracked = ["research/func_800C5384_candidates.cpp", "research/func_800C5384.ld", "tools/verify_func_800C5384.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(fixtures),
        "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "all three callee addresses in order and preservation of the first callee's return across five distinct return-value sets",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C5384.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C5384.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C5384-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(fixtures)} DOL-vs-C cases for {NAME}")

if __name__ == "__main__":
    main()
