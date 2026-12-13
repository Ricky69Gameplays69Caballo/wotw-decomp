"""Verify all eight initializer entry points spanning the DOL's 0x180-byte range."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import PowerPCMachine, ROOT, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_LR, UC_PPC_REG_MSR)

BASE = ROOT / "research/func_800ACDA4_candidates.cpp"
ENTRIES = [
    ("func_800ACDA4", 0x800ACDA4, 0x80191AB8, "func_800ACD40", 0x800ACD40),
    ("func_800ACDD4", 0x800ACDD4, 0x80191A98, "func_800ACD74", 0x800ACD74),
    ("func_800ACE04", 0x800ACE04, 0x80191A78, "func_800ACD74", 0x800ACD74),
    ("func_800ACE34", 0x800ACE34, 0x80191A58, "func_800ACD74", 0x800ACD74),
    ("func_800ACE64", 0x800ACE64, 0x80191A38, "func_800ACD74", 0x800ACD74),
    ("func_800ACE94", 0x800ACE94, 0x80191A18, "func_800ACDA4", 0x800ACDA4),
    ("func_800ACEC4", 0x800ACEC4, 0x801919F8, "func_800ACDA4", 0x800ACDA4),
    ("func_800ACEF4", 0x800ACEF4, 0x801919D8, "func_800ACDA4", 0x800ACDA4),
]
OBJECT = 0x81630000
FLAGS = [0, 1, 2, 3, 0xFFFFFFFF]

def compile_object():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "acda4-batch-global"), ("ZIG_LOCAL_CACHE_DIR", "acda4-batch-local")):
        path = ROOT / "build" / folder
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    obj = ROOT / "build/research/func_800ACDA4_batch.o"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-ffunction-sections", "-fno-inline", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off",
        "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT),
        "-I", str(ROOT / "include"), "-c", str(BASE), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    return obj, linker

def link_entry(obj, linker, entry):
    name, address, _, delegate_name, delegate_address = entry
    path = ROOT / "build/research" / (name + "_candidate.ld")
    elf = ROOT / "build/research" / (name + "_candidate.elf")
    sections = ["SECTIONS", "{", "  /DISCARD/ : { *(.eh_frame*) }"]
    if delegate_name == "func_800ACDA4" and name != "func_800ACDA4":
        sections.extend(["  . = 0x800ACDA4;", "  .base : { *(.text.func_800ACDA4) }"])
    sections.extend([f"  . = {address:#x};", f"  .entry : {{ *(.text.{name}) }}", "}"])
    path.write_text("\n".join(sections) + "\n", encoding="utf-8")
    args = [str(linker), "-m", "elf32ppc", "-T", str(path), "--gc-sections", "-u", name,
            f"--defsym=func_800ACD40=0x800ACD40", f"--defsym=func_800ACD74=0x800ACD74"]
    if delegate_name == "func_800ACDA4" and name != "func_800ACDA4":
        # The child helper is linked from the same C source at its original address.
        args.extend(["-u", "func_800ACDA4"])
    args.extend([str(obj), "-o", str(elf)])
    subprocess.run(args, cwd=ROOT, check=True)
    return elf, path

def run(dol, elf, entry, candidate, flags):
    name, address, _, delegate_name, delegate_address = entry
    machine = PowerPCMachine(dol, {name: (address, None)}, elf=elf if candidate else None,
                             use_original_symbols=candidate)
    cpu = machine.cpu
    # Stop at the delegated initializer boundary, so each entry's own write and
    # argument forwarding are observed independently of the shared child's body.
    cpu.mem_write(delegate_address, bytes.fromhex("4e800020"))
    cpu.mem_write(OBJECT, bytes(0x40))
    observed = []
    def hook(uc, current, size, user):
        if current == delegate_address:
            word = int.from_bytes(uc.mem_read(OBJECT, 4), "big")
            observed.append((uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4), word))
    cpu.hook_add(UC_HOOK_CODE, hook)
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_3, OBJECT)
    cpu.reg_write(UC_PPC_REG_4, flags)
    cpu.emu_start(machine.symbols[name], STOP, count=1000)
    return observed

def main():
    obj, linker = compile_object()
    dol = Dol(ROOT / "baserom.dol")
    elf_hashes, generated_linkers = {}, []
    for entry in ENTRIES:
        name, address, vtable, delegate, delegate_address = entry
        elf, linker_script = link_entry(obj, linker, entry)
        elf_hashes[f"build/research/{elf.name}"] = hashlib.sha256(elf.read_bytes()).hexdigest()
        generated_linkers.append(linker_script)
        for flags in FLAGS:
            original = run(dol, None, entry, False, flags)
            candidate = run(dol, elf, entry, True, flags)
            expected = [(OBJECT, flags, vtable)]
            if original != candidate or candidate != expected:
                raise SystemExit(f"{name} flags={flags:#x}: DOL={original}, C={candidate}, expected={expected}")
    tracked = ["research/func_800ACDA4_candidates.cpp", "tools/verify_func_800ACDA4.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": "func_800ACDA4", "cases": len(ENTRIES) * len(FLAGS),
        "calls_compared": {"func_800ACDA4": len(ENTRIES) * len(FLAGS)},
        "per_function_addresses": {"func_800ACDA4": 0x800ACDA4},
        "entry_points": [{"name": name, "address": f"0x{address:08X}", "vtable": f"0x{vtable:08X}",
                          "delegate": delegate, "cases": len(FLAGS)}
                         for name, address, vtable, delegate, _ in ENTRIES],
        "comparison": "all eight constructor entries' vtable writes and forwarded object/flags at their first shared-initializer boundary, for five flag values each",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_sha256_by_path": elf_hashes}
    (ROOT / "build/research/func-800ACDA4-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(ENTRIES) * len(FLAGS)} DOL-vs-C cases across all eight entries in the 0x180-byte range")

if __name__ == "__main__":
    main()
