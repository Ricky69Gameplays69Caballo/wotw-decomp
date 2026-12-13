"""Differentially verify PSR_ReturnGeometryFromID against the pristine DOL."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
    UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_14,
    UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR,
    UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME="PSR_ReturnGeometryFromID"
ADDRESS=0x800B6CC8
COPY,REPORT=0x80082BC4,0x8008A9B4
CONTEXT,TABLE,NAMES=0x81700000,0x81710000,0x81740000
SOURCE=ROOT/"research/psr_geometry_lookup_candidate.cpp"
LINKER=ROOT/"research/psr_geometry_lookup_candidate.ld"
REPORT_PATH=ROOT/"build/research/psr-geometry-lookup-verification.json"

def packed_name_key(raw):
    def signed(value): return value if value < 0x80 else value - 0x100
    return (signed(raw[0]) | (signed(raw[1]) << 8) |
            (signed(raw[2]) << 16) | (signed(raw[3]) << 24)) & 0xFFFFFFFF

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","psr-geometry-zig-global"),("ZIG_LOCAL_CACHE_DIR","psr-geometry-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj=ROOT/"build/research/psr_geometry_lookup_candidate.o"
    elf=ROOT/"build/research/psr_geometry_lookup_candidate.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding",
        "-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize",
        "-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),
        "-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,
        str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,count,name_bytes,keys):
    machine=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None)
    c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.mem_write(CONTEXT,bytes(0x20)); c.mem_write(TABLE,bytes(max(1,count)*0x9C+0x20)); c.mem_write(NAMES,name_bytes)
    c.mem_write(CONTEXT,struct.pack(">I",count)); c.mem_write(CONTEXT+8,struct.pack(">I",TABLE))
    for i,key in enumerate(keys): c.mem_write(TABLE+i*0x9C+4,struct.pack(">I",key&0xffffffff))
    calls=[]
    def dependency(uc,address,size,user):
        if address==COPY:
            dst=uc.reg_read(UC_PPC_REG_3); src=uc.reg_read(UC_PPC_REG_4); length=uc.reg_read(UC_PPC_REG_5)
            payload=bytes(uc.mem_read(src,length)); calls.append(("copy",payload,length))
            uc.mem_write(dst,payload)
        else:
            fmt=uc.reg_read(UC_PPC_REG_3); text=uc.reg_read(UC_PPC_REG_4)
            copied=bytes(uc.mem_read(text,5)); calls.append(("report",fmt,copied))
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,dependency,begin=COPY,end=COPY)
    c.hook_add(UC_HOOK_CODE,dependency,begin=REPORT,end=REPORT)
    c.reg_write(UC_PPC_REG_3,CONTEXT); c.reg_write(UC_PPC_REG_4,NAMES)
    c.emu_start(machine.symbols[NAME] if candidate else ADDRESS,STOP,count=20000)
    return (c.reg_read(UC_PPC_REG_3),bytes(c.mem_read(CONTEXT,0x20)),bytes(c.mem_read(TABLE,max(1,count)*0x9C+0x20)),calls,
        tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)),
        tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),
        tuple(c.reg_read(r) for r in (UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_13,UC_PPC_REG_LR)))

def main():
    REPORT_PATH.parent.mkdir(parents=True,exist_ok=True); REPORT_PATH.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol"); elf=build(); cases=[]; rng=random.Random(0xB6CC)
    keyspecial=[0,1,0x20202020,0x41424344,0x80808080,0xFFFFFFFF,0x007F80FF]
    for count in (0,1,2,3,7,16,64,255):
        for index in (-1,0,count//2,count-1):
            for key in keyspecial:
                keys=[rng.getrandbits(32) for _ in range(count)]
                if 0<=index<count: keys[index]=key
                raw=struct.pack(">I",key); name_bytes=raw+bytes(rng.randbytes(28)); packed=packed_name_key(raw)
                if 0<=index<count: keys[index]=packed
                cases.append((count,name_bytes,keys))
    for _ in range(400):
        count=rng.randrange(0,100); keys=[rng.getrandbits(32) for _ in range(count)]
        raw=bytes(rng.randbytes(4)); index=rng.randrange(count) if count and rng.random()<0.65 else -1
        if index>=0: keys[index]=packed_name_key(raw)
        name_bytes=raw+bytes(rng.randbytes(28))
        cases.append((count,name_bytes,keys))
    for i,(count,name_bytes,keys) in enumerate(cases):
        a=execute(dol,elf,False,0xB6CC0000+i,count,name_bytes,keys)
        b=execute(dol,elf,True,0xB6CC0000+i,count,name_bytes,keys)
        if a!=b: raise AssertionError({"case":i,"count":count,"name":name_bytes[:4].hex(),"equal_parts":[a[j]==b[j] for j in range(len(a))],"returns":(a[0],b[0]),"calls":(a[3],b[3])})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    rep={"status":"passed","name":NAME,"address":ADDRESS,"size":188,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},
        "dependencies":["func_80082BC4 and OSReport intercepted identically; copied name and diagnostic format/content compared"],
        "scope":"Full geometry-name table lookup and missing-name diagnostic path, tested across zero/varied table counts, hits at multiple indices, signed-byte name keys and misses.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/psr_geometry_lookup_candidate.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT_PATH.write_text(json.dumps(rep,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL geometry lookup comparisons")

if __name__=="__main__": main()
