"""Differentially verify a scene-record update routine against the DOL."""
import hashlib, json, os, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STACK, STOP, load_default_tools
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS = "func_800CEB58", 0x800CEB58
OBJECT, TABLE, MODE = 0x816A2000, 0x80243580, 0x80259EA0
CASES = [(3, 0, 0x11111111), (0, 0, 0x12345678), (2, 1, 0xAABBCCDD),
         (4, 3, 0x80000000), (0xFFFFFFFF, 7, 0), (1, 15, 0xDEADBEEF)]

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "ceb58-global"), ("ZIG_LOCAL_CACHE_DIR", "ceb58-local")):
        path = ROOT / "build" / folder; path.mkdir(parents=True, exist_ok=True); env[key] = str(path)
    src, obj, elf = ROOT / "research/func_800CEB58_candidates.cpp", ROOT / "build/research/func_800CEB58.o", ROOT / "build/research/func_800CEB58.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800CEB58.ld"), "--gc-sections", f"-u{NAME}", str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, mode, index, value):
    m = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None, use_original_symbols=candidate); c=m.cpu
    c.mem_write(MODE, mode.to_bytes(4, "big")); c.mem_write(OBJECT, bytes(0x20)); c.mem_write(OBJECT + 0x18, index.to_bytes(4, "big"))
    initial = bytearray(16 * 0x60)
    for i in range(16):
        initial[i*0x60:i*0x60+8] = ((0xA0000000+i).to_bytes(4,"big") + (0x13572468+i).to_bytes(4,"big"))
        c.mem_write(TABLE+i*0x60, bytes(initial[i*0x60:i*0x60+0x60]))
    initial = bytes(c.mem_read(TABLE, len(initial)))
    for i in range(32): c.reg_write(UC_PPC_REG_0+i, 0)
    c.reg_write(UC_PPC_REG_1, STACK); c.reg_write(UC_PPC_REG_LR, STOP); c.reg_write(UC_PPC_REG_MSR, 0x2000); c.reg_write(UC_PPC_REG_13, 0x802613A0)
    c.reg_write(UC_PPC_REG_3, OBJECT); c.reg_write(UC_PPC_REG_4, value)
    c.emu_start(ADDRESS, STOP, count=1000)
    return bytes(c.mem_read(TABLE, len(initial))), c.reg_read(UC_PPC_REG_1)

def main():
    elf, dol = build(), Dol(ROOT/"baserom.dol")
    for mode, index, value in CASES:
        original=run(dol,elf,False,mode,index,value); candidate=run(dol,elf,True,mode,index,value)
        if original != candidate: raise SystemExit(f"mode={mode:#x} index={index} value={value:#x}: table or stack differs")
    tracked=["research/func_800CEB58_candidates.cpp","research/func_800CEB58.ld","tools/verify_func_800CEB58.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},
        "comparison":"all 16 indexed records and restored stack matched for disabled, active and nonstandard modes, including untouched neighbors",
        "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_800CEB58.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_800CEB58.elf").read_bytes()).hexdigest()}
    (ROOT/"build/research/func-800CEB58-verification.json").write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__ == "__main__": main()
