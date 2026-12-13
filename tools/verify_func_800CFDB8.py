"""Verify traversal of the renderer context queue against the pristine DOL."""
import hashlib,json,os,random,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,
    UC_PPC_REG_13,UC_PPC_REG_14,UC_PPC_REG_FPR14,UC_PPC_REG_LR,UC_PPC_REG_CR,
    UC_PPC_REG_CTR,UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME,ADDRESS="func_800CFDB8",0x800CFDB8
HEAD,NODES=0x80259EA8,0x816DA000
SOURCE=ROOT/"research/func_800CFDB8_candidates.cpp"
LINKER=ROOT/"research/func_800CFDB8.ld"
REPORT=ROOT/"build/research/func-800CFDB8-verification.json"

def build():
    zig,linker=load_default_tools();env=os.environ.copy()
    for key,d in (("ZIG_GLOBAL_CACHE_DIR","cfdb8-zig-global"),("ZIG_LOCAL_CACHE_DIR","cfdb8-zig-local")):
        path=ROOT/"build"/d;path.mkdir(parents=True,exist_ok=True);env[key]=str(path)
    obj,elf=ROOT/"build/research/func_800CFDB8.o",ROOT/"build/research/func_800CFDB8.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding",
        "-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize",
        "-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),
        "-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,
        str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,count):
    machine=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None);c=machine.cpu;rng=random.Random(seed)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18):c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_2,0x802713A0);c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32));c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32));c.reg_write(UC_PPC_REG_FPSCR,0);c.reg_write(UC_PPC_REG_MSR,0x2000)
    block=bytearray(rng.randbytes(0x400))
    for i in range(count):
        addr=NODES+i*0x40; nxt=NODES+(i+1)*0x40 if i+1<count else 0
        struct.pack_into(">I",block,i*0x40,nxt)
    c.mem_write(NODES,bytes(block));c.mem_write(HEAD,struct.pack(">I",NODES if count else 0))
    calls=[]
    def dispatch(uc,address,size,user):
        calls.append(uc.reg_read(UC_PPC_REG_3));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,dispatch,begin=0x800D0204,end=0x800D0204)
    c.emu_start(machine.symbols[NAME] if candidate else ADDRESS,STOP,count=100000)
    return (calls,bytes(c.mem_read(NODES,0x400)),bytes(c.mem_read(HEAD,4),),c.reg_read(UC_PPC_REG_1),
        c.reg_read(UC_PPC_REG_2),c.reg_read(UC_PPC_REG_13),c.reg_read(UC_PPC_REG_LR),
        tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)),tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),
        c.reg_read(UC_PPC_REG_CR)&0x00FFF000)

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol");elf=build()
    for n,count in enumerate((0,1,2,3,4,8,12,16)):
        a=execute(dol,elf,False,0xCFDB8000+n,count);b=execute(dol,elf,True,0xCFDB8000+n,count)
        if a!=b:raise AssertionError({"case":n,"count":count,"calls_original":a[0],"calls_candidate":b[0],"equal_parts":[a[i]==b[i] for i in range(len(a))]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    rep={"status":"passed","name":NAME,"address":ADDRESS,"size":64,"dol_sha1":dol.sha1,"cases":8,
        "calls_compared":{"func_800CFDB8":8,"func_800D0204":46},"per_function_addresses":{NAME:ADDRESS},
        "dependencies":["func_800D0204@0x800D0204 intercepted identically; each context pointer compared"],
        "scope":"Checks empty, singleton, and linked queue traversals of lengths 2, 3, 4, 8, 12, and 16. Compares exact dispatch order, full queue memory, head pointer, stack/SDA/LR, saved GPR/FPR and preserved CR. Dispatcher body is intercepted identically to isolate list traversal.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/func_800CFDB8.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(rep,indent=2)+"\n");print("PASS: 8 pristine-DOL traversal scenarios")

if __name__=="__main__":main()
