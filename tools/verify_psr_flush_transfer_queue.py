"""Differentially verify the renderer deferred-transfer queue drain routine."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
    UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_14,
    UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR,
    UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME="func_800B19B8"
ADDRESS=0x800B19B8
MEM=0x81700000
MEM_SIZE=0x30000
PENDING,HEAD,SECOND=0x80188654,0x80188650,0x80188658
COPY,FLUSH,INVALIDATE=0x800827D0,0x80089D50,0x80089DAC
SOURCE=ROOT/"research/psr_flush_transfer_queue_candidate.cpp"
LINKER=ROOT/"research/psr_flush_transfer_queue_candidate.ld"
REPORT=ROOT/"build/research/psr-flush-transfer-queue-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","psr-flush-queue-zig-global"),("ZIG_LOCAL_CACHE_DIR","psr-flush-queue-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj=ROOT/"build/research/psr_flush_transfer_queue_candidate.o"
    elf=ROOT/"build/research/psr_flush_transfer_queue_candidate.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding",
        "-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize",
        "-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),
        "-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,
        str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,scenario):
    machine=PowerPCMachine(dol,{NAME:(ADDRESS,None)},elf=elf if candidate else None)
    c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.mem_write(MEM,bytes(rng.randbytes(MEM_SIZE)))
    pending,second,nodes=scenario
    c.mem_write(PENDING,struct.pack(">I",pending&0xffffffff)); c.mem_write(SECOND,struct.pack(">I",second&0xffffffff))
    for i,node in enumerate(nodes):
        address=MEM+0x1000+i*0x1000; owner=MEM+0x20000+i*0x100
        entries=MEM+0x8000+i*0x1000
        next_node=MEM+0x1000+(i+1)*0x1000 if i+1<len(nodes) else 0
        c.mem_write(address,struct.pack(">IIII",next_node,owner,len(node),entries))
        c.mem_write(owner+4,struct.pack(">I",0xA5A50000+i))
        for j,(flags,src,dst,data) in enumerate(node):
            srcptr=MEM+0x10000+((i*16+j)*0x100)
            dstptr=MEM+0x18000+((i*16+j)*0x100)
            payload=data[:64]
            if src: c.mem_write(srcptr,payload)
            c.mem_write(entries+j*0x10,struct.pack(">IIII",flags,srcptr if src else 0,dstptr,len(payload)))
    c.mem_write(HEAD,struct.pack(">I",MEM+0x1000 if nodes else 0))
    calls=[]
    def dependency(uc,address,size,user):
        if address==COPY:
            dst=uc.reg_read(UC_PPC_REG_3); src=uc.reg_read(UC_PPC_REG_4); n=uc.reg_read(UC_PPC_REG_5)
            payload=bytes(uc.mem_read(src,n)); calls.append(("copy",src-MEM,dst-MEM,n,payload))
            if n: uc.mem_write(dst,payload)
        else:
            dst=uc.reg_read(UC_PPC_REG_3); n=uc.reg_read(UC_PPC_REG_4)
            calls.append(("invalidate" if address==INVALIDATE else "flush",dst-MEM,n))
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    for address in (COPY,FLUSH,INVALIDATE): c.hook_add(UC_HOOK_CODE,dependency,begin=address,end=address)
    c.emu_start(machine.symbols[NAME] if candidate else ADDRESS,STOP,count=100000)
    return (bytes(c.mem_read(MEM,MEM_SIZE)),bytes(c.mem_read(PENDING-8,16)),calls,
        tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)),
        tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),
        tuple(c.reg_read(r) for r in (UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_13,UC_PPC_REG_LR)))

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol"); elf=build(); cases=[]; rng=random.Random(0xB19B8)
    for pending in (-1,0,1,2,0x7fffffff,0x80000000):
        for count in (0,1,2,7):
            for nodes_n in (0,1,3):
                nodes=[]
                for i in range(nodes_n):
                    entries=[]
                    for j in range(count):
                        flags=rng.choice((0,0x4000,0x8000,0xffffffff))
                        src=rng.randrange(5)!=0; size=rng.choice((0,1,3,4,15,16,31,32,63))
                        entries.append((flags,src,True,bytes(rng.randbytes(size))))
                    nodes.append(entries)
                cases.append((pending,rng.getrandbits(32),nodes))
    for _ in range(300):
        pending=rng.choice((-2,-1,0,1,2,3,0x7fffffff,0x80000000,rng.getrandbits(32)))
        nodes=[]
        for i in range(rng.randrange(4)):
            entries=[]
            for _ in range(rng.randrange(9)):
                flags=rng.getrandbits(32); src=rng.random()<0.8; size=rng.randrange(65)
                entries.append((flags,src,True,bytes(rng.randbytes(size))))
            nodes.append(entries)
        cases.append((pending,rng.getrandbits(32),nodes))
    for i,scenario in enumerate(cases):
        a=execute(dol,elf,False,0xB19B8000+i,scenario); b=execute(dol,elf,True,0xB19B8000+i,scenario)
        if a!=b: raise AssertionError({"case":i,"pending":scenario[0],"nodes":len(scenario[2]),"equal_parts":[a[j]==b[j] for j in range(len(a))],"calls":(a[2],b[2])})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    rep={"status":"passed","name":NAME,"address":ADDRESS,"size":240,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},
        "dependencies":["PPC memcpy and cache flush/invalidate calls captured identically; copy effects, arguments and ordering compared"],
        "scope":"Full deferred transfer queue traversal, descriptor filtering, data copies, cache-operation selection, node/owner cleanup and global queue reset. Cache helper internals are not included.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/psr_flush_transfer_queue_candidate.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(rep,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL transfer-queue comparisons")

if __name__=="__main__": main()
