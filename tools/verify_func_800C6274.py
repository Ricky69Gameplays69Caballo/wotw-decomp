"""Verify the DVD stream open/allocation path against the pristine DOL."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS = "func_800C6274", 0x800C6274
DVD, LOG_A, LOG_B = 0x80092D1C, 0x800C03A8, 0x800C0460
DESC, BUSY, SLOT, NEXT = 0x80209224, 0x80209220, 0x802092A0, 0x80209300
BUFFER, PATH, SDA = 0x81600000, 0x81700000, 0x802613A0

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "c6274-global"), ("ZIG_LOCAL_CACHE_DIR", "c6274-local")):
        p = ROOT / "build" / folder; p.mkdir(parents=True, exist_ok=True); env[key] = str(p)
    src = ROOT / "research/func_800C6274_candidates.cpp"
    obj, elf = ROOT / "build/research/func_800C6274.o", ROOT / "build/research/func_800C6274.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    args = [str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C6274.ld"), "--gc-sections", "-u", NAME]
    args.extend(f"--defsym={n}={a:#x}" for n, a in (("DVDFastOpen", DVD), ("func_800C03A8", LOG_A), ("func_800C0460", LOG_B)))
    args.extend([str(obj), "-o", str(elf)]); subprocess.run(args, cwd=ROOT, check=True); return elf

def run(dol, elf, candidate, busy, open_plan, file_size, buffer_size, mode):
    m = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None, use_original_symbols=candidate); c = m.cpu
    c.mem_write(BUSY, busy.to_bytes(4, "big")); c.mem_write(SLOT, (0xDEADBEEF).to_bytes(4, "big")); c.mem_write(NEXT, (0xCAFEBABE).to_bytes(4, "big"))
    c.mem_write(DESC, bytes((i * 37 + 11) & 255 for i in range(0x200)))
    c.mem_write(DESC + 0x34, (0xFEEDFACE).to_bytes(4, "big")); c.mem_write(DESC + 0x4C, BUFFER.to_bytes(4, "big"))
    c.mem_write(BUFFER, bytes([0xA5]) * 0x10000); c.mem_write(PATH, b"stream-test.bin\0")
    for addr in (DVD, LOG_A, LOG_B): c.mem_write(addr, bytes.fromhex("4e800020"))
    plan = list(open_plan); opens, logs = [], []
    def hook(uc, pc, size, user):
        if pc == DVD:
            call = len(opens); opens.append((uc.reg_read(UC_PPC_REG_3), uc.reg_read(UC_PPC_REG_4)))
            success = plan[call] if call < len(plan) else 0
            if call == 0 and success: uc.mem_write(uc.reg_read(UC_PPC_REG_4) + 0x34, file_size.to_bytes(4, "big"))
            if call == 1 and success: uc.mem_write(uc.reg_read(UC_PPC_REG_4) + 0x34, (0x76543210).to_bytes(4, "big"))
            uc.reg_write(UC_PPC_REG_3, success)
        elif pc in (LOG_A, LOG_B):
            format_address = uc.reg_read(UC_PPC_REG_3)
            path_arg = uc.reg_read(UC_PPC_REG_4) if format_address in (0x800F9B30, 0x800F9B50) else None
            logs.append((pc, format_address, path_arg))
    c.hook_add(UC_HOOK_CODE, hook)
    for addr in (DVD, LOG_A, LOG_B): c.mem_write(addr, bytes.fromhex("4e800020"))
    for i in range(32): c.reg_write(UC_PPC_REG_0 + i, 0)
    c.reg_write(UC_PPC_REG_1, STACK); c.reg_write(UC_PPC_REG_LR, STOP); c.reg_write(UC_PPC_REG_MSR, 0x2000); c.reg_write(UC_PPC_REG_13, SDA)
    c.reg_write(UC_PPC_REG_3, PATH); c.reg_write(UC_PPC_REG_4, buffer_size); c.reg_write(UC_PPC_REG_5, mode)
    c.emu_start(m.symbols[NAME], STOP, count=500000)
    return (c.reg_read(UC_PPC_REG_3), opens, logs, bytes(c.mem_read(BUSY, 0x200)),
            bytes(c.mem_read(BUFFER, 0x10000)), tuple(c.reg_read(UC_PPC_REG_0 + r) for r in range(14, 32)), c.reg_read(UC_PPC_REG_1))

def main():
    elf, dol = build(), Dol(ROOT / "baserom.dol")
    cases = [(1, [], 0, 0x24000, 3), (0, [0], 0x12345, 0x24000, 3),
             (0, [1], 0, 0x24000, 3), (0, [1, 0], 0x12345, 0x24000, 3),
             (0, [1, 1], 1, 0x24000, 3), (0, [1, 1], 0x20, 0x28000, 1),
             (0, [1, 1], 0x21, 0x30000, 2), (0, [1, 1], 0x12345, 0x24000, 3)]
    for args in cases:
        original = run(dol, elf, False, *args); candidate = run(dol, elf, True, *args)
        if original != candidate or original[5] != (0,) * 18 or original[6] != STACK:
            raise SystemExit(f"scenario={args}: return/open/log equal={original[:3] == candidate[:3]}, state equal={original[3] == candidate[3]}, buffer equal={original[4] == candidate[4]}, regs/stack={(original[5], original[6]) == (candidate[5], candidate[6])}")
    tracked = ["research/func_800C6274_candidates.cpp", "research/func_800C6274.ld", "tools/verify_func_800C6274.py", "tools/ppc_harness.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "suite": NAME, "cases": len(cases),
        "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
        "comparison": "DOL/C compare return values, DVD open order/arguments, diagnostics, 0x200-byte stream descriptor state, full 64 KiB zeroed read buffer, callee-saved GPRs and restored stack across busy, open failure, zero-size, aligned-size and success paths",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/func_800C6274.elf", "elf_sha256": hashlib.sha256((ROOT / "build/research/func_800C6274.elf").read_bytes()).hexdigest()}
    (ROOT / "build/research/func-800C6274-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {len(cases)} complete stream-open cases for {NAME}")

if __name__ == "__main__": main()
