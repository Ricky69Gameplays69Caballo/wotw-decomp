"""Differentially verify animation table mapping against the pristine DOL."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3,
    UC_PPC_REG_13, UC_PPC_REG_14, UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_CR,
    UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR)

NAME, ADDRESS, CHANNEL = "func_800D0774", 0x800D0774, 0x816D8000
SOURCE = ROOT / "research/func_800D0774_candidates.cpp"
LINKER = ROOT / "research/func_800D0774.ld"
REPORT = ROOT / "build/research/func-800D0774-verification.json"

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "d0774-zig-global"), ("ZIG_LOCAL_CACHE_DIR", "d0774-zig-local")):
        path = ROOT / "build" / dirname; path.mkdir(parents=True, exist_ok=True); env[key] = str(path)
    obj, elf = ROOT / "build/research/func_800D0774.o", ROOT / "build/research/func_800D0774.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(SOURCE), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER), "--gc-sections", "-u", NAME,
        str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def execute(dol, elf, candidate, seed, x, y, speed_x, speed_y, active, mode, scale_x, scale_y):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None); c = machine.cpu
    rng = random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i, rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i, rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1, STACK); c.reg_write(UC_PPC_REG_2, 0x802713A0)
    c.reg_write(UC_PPC_REG_13, 0x802613A0); c.reg_write(UC_PPC_REG_LR, STOP)
    c.reg_write(UC_PPC_REG_CR, rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR, rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER, rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR, 0)
    c.reg_write(UC_PPC_REG_MSR, 0x2000)
    rec = bytearray(rng.randbytes(0x2C))
    for off,val in ((8,x),(0xC,y),(0x10,speed_y),(0x14,speed_x)):
        struct.pack_into(">f",rec,off,val)
    struct.pack_into(">I",rec,0x18,active); c.mem_write(CHANNEL,bytes(rec)); c.reg_write(UC_PPC_REG_3,CHANNEL)
    c.mem_write(0x80259EA0,struct.pack(">I",mode)); c.mem_write(0x80259EB0,struct.pack(">ff",scale_x,scale_y))
    entry=machine.symbols[NAME] if candidate else ADDRESS; c.emu_start(entry,STOP,count=50000)
    saved_gprs=tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18))
    saved_fprs=tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18))
    return (bytes(c.mem_read(CHANNEL,0x2C)),bytes(c.mem_read(0x80259EA0,0x14)),c.reg_read(UC_PPC_REG_1),
        c.reg_read(UC_PPC_REG_2),c.reg_read(UC_PPC_REG_13),c.reg_read(UC_PPC_REG_LR),saved_gprs,saved_fprs,
        c.reg_read(UC_PPC_REG_CR)&0x00FFF000)

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol"); elf=build()
    tau=struct.unpack(">f",dol.read(0x8025ADE0,4))[0]
    angles=[-tau,-tau+0.001,-3.1415927,-1.0,-0.0001,-0.0,0.0,0.0001,1.0,3.1415927,tau-0.001,tau]
    cases=[]
    for mode in (0,3,2,5):
        for active in (0,1):
            for x in angles:
                y=angles[(len(cases)*7+3)%len(angles)]
                cases.append((x,y,0.7,-0.4,active,mode,100.0,360.0))
    rng=random.Random(0xD0774)
    for _ in range(384):
        cases.append((rng.uniform(-tau,tau),rng.uniform(-tau,tau),rng.uniform(-3,3),rng.uniform(-3,3),
            1,rng.choice((0,3)),rng.uniform(50,200),rng.uniform(180,720)))
    for n,args in enumerate(cases):
        expected=execute(dol,elf,False,0xD0774000+n,*args); actual=execute(dol,elf,True,0xD0774000+n,*args)
        if expected!=actual:
            raise AssertionError({"case":n,"inputs":args,"record_equal":expected[0]==actual[0],
                "global_equal":expected[1]==actual[1],"record_expected":expected[0].hex(),"record_actual":actual[0].hex(),
                "abi_equal":expected[2:]==actual[2:]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    rep={"status":"passed","name":NAME,"address":ADDRESS,"size":388,"dol_sha1":dol.sha1,"cases":len(cases),
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},
        "dependencies":["__cvt_fp2unsigned@0x8007FF04","func_800CDC64@0x800CDC64","original table bytes at 0x8018FA10","SDA constants at 0x8025ADD8-0x8025ADE4"],
        "scope":"Compares complete 0x2c channel record, affected SDA mode/scale globals, stack/SDA/LR, saved GPR/FPR state and preserved CR. Covers inactive early return, mode 3 and alternate modes, positive/negative/zero angular boundaries across +/-tau and 384 deterministic random cases. The original table and conversion helper are used in both executions; the mode getter executes unchanged from DOL.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/func_800D0774.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(rep,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL differential cases")

if __name__=="__main__": main()
