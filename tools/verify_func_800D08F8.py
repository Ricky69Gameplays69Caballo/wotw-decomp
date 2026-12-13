"""Differentially verify animation-channel completion against the pristine DOL."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_14,
    UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13, UC_PPC_REG_FPR14,
    UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER,
    UC_PPC_REG_FPSCR, UC_PPC_REG_MSR)

NAME, ADDRESS = "func_800D08F8", 0x800D08F8
CHANNEL, STATE = 0x816D8000, 0x816D9000
SOURCE = ROOT / "research/func_800D08F8_candidates.cpp"
LINKER = ROOT / "research/func_800D08F8.ld"
REPORT = ROOT / "build/research/func-800D08F8-verification.json"

def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "d08f8-zig-global"),
                         ("ZIG_LOCAL_CACHE_DIR", "d08f8-zig-local")):
        path = ROOT / "build" / dirname
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    obj, elf = ROOT / "build/research/func_800D08F8.o", ROOT / "build/research/func_800D08F8.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(SOURCE), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER), "--gc-sections", "-u", NAME,
        str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def execute(dol, elf, candidate, seed, active, configured, index, flags):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None)
    c = machine.cpu
    rng = random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0 + i, rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14 + i, rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1, STACK); c.reg_write(UC_PPC_REG_2, 0x802713A0)
    c.reg_write(UC_PPC_REG_13, 0x802613A0); c.reg_write(UC_PPC_REG_LR, STOP)
    c.reg_write(UC_PPC_REG_CR, rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR, rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER, rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR, 0)
    c.reg_write(UC_PPC_REG_MSR, 0x2000)
    channel = bytearray(rng.randbytes(0x20))
    struct.pack_into(">III", channel, 0x08, configured, index, active)
    state = bytearray(rng.randbytes(0x220))
    struct.pack_into(">I", state, 0x1C, flags)
    c.mem_write(CHANNEL, bytes(channel)); c.mem_write(STATE, bytes(state))
    c.reg_write(UC_PPC_REG_3, CHANNEL); c.reg_write(UC_PPC_REG_4, STATE)
    c.emu_start(machine.symbols[NAME] if candidate else ADDRESS, STOP, count=10000)
    saved_gprs = tuple(c.reg_read(UC_PPC_REG_14 + i) for i in range(18))
    saved_fprs = tuple(c.reg_read(UC_PPC_REG_FPR14 + i) for i in range(18))
    return (bytes(c.mem_read(CHANNEL, 0x20)), bytes(c.mem_read(STATE, 0x220)),
        c.reg_read(UC_PPC_REG_1), c.reg_read(UC_PPC_REG_2), c.reg_read(UC_PPC_REG_13),
        c.reg_read(UC_PPC_REG_LR), saved_gprs, saved_fprs, c.reg_read(UC_PPC_REG_CR) & 0x00FFF000)

def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol = Dol(ROOT / "baserom.dol")
    if dol.sha1 != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab": raise ValueError("wrong DOL revision")
    elf = build()
    cases = [(a, b, i, f) for a in (0, 1, 0xFFFFFFFF) for b in (0, 1) for i in range(24)
             for f in (0, 0xFFFFFFFF, 0x200000, 0x400000)]
    rng = random.Random(0xD08F8)
    cases += [(rng.getrandbits(32), rng.choice((0, 1)), rng.randrange(24), rng.getrandbits(32)) for _ in range(512)]
    for n, (active, configured, index, flags) in enumerate(cases):
        seed = 0xD08F8000 + n
        expected = execute(dol, elf, False, seed, active, configured, index, flags)
        actual = execute(dol, elf, True, seed, active, configured, index, flags)
        if expected != actual:
            raise AssertionError({"case":n,"inputs":(active,configured,index,hex(flags)),
                "channel_equal":expected[0]==actual[0],"state_equal":expected[1]==actual[1],
                "state_expected":expected[1][0x1F0:0x1FA].hex(),"state_actual":actual[1][0x1F0:0x1FA].hex(),
                "abi_equal":expected[2:]==actual[2:]})
    tracked = [SOURCE, LINKER, Path(__file__), ROOT/"tools/ppc_harness.py", ROOT/"tools/dol.py", ROOT/"baserom.dol"]
    report = {"status":"passed","name":NAME,"address":ADDRESS,"size":136,"dol_sha1":dol.sha1,
        "cases":len(cases),"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},
        "scope":"Compares full 0x20-byte animation channel and 0x220-byte state, stack/SDA/LR, saved GPR/FPR and preserved CR. Covers active/inactive channel, configured/unconfigured branch, all 24 table indices and 512 deterministic randomized flag/channel combinations. The 24-entry u16 table at 0x80190288 is read from the pristine DOL in both runs.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/func_800D08F8.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL differential cases")

if __name__ == "__main__": main()
