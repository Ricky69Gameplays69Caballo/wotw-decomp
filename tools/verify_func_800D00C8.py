"""Verify renderer-context queue removal against the pristine DOL."""
import hashlib,json,os,random,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,
    UC_PPC_REG_13,UC_PPC_REG_14,UC_PPC_REG_FPR14,UC_PPC_REG_LR,UC_PPC_REG_CR,
    UC_PPC_REG_CTR,UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME,ADDRESS="func_800D00C8",0x800D00C8
NODE_BASE,RESOURCE=0x816DA000,0x816DB000
SOURCE=ROOT/"research/func_800D00C8_candidates.cpp"
LINKER=ROOT/"research/func_800D00C8.ld"
REPORT=ROOT/"build/research/func-800D00C8-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,d in (("ZIG_GLOBAL_CACHE_DIR","d00c8-zig-global"),("ZIG_LOCAL_CACHE_DIR","d00c8-zig-local")):
        path=ROOT/"build"/d; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj,elf=ROOT/"build/research/func_800D00C8.o",ROOT/"build/research/func_800D00C8.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding",
        "-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize",
        "-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),
        "-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,
        str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,remove_index,node_count):
    machine=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_2,0x802713A0);c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32));c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32));c.reg_write(UC_PPC_REG_FPSCR,0);c.reg_write(UC_PPC_REG_MSR,0x2000)
    nodes=bytearray(rng.randbytes(0x200))
    for i in range(node_count):
        addr=NODE_BASE+i*0x40
        struct.pack_into(">II",nodes,i*0x40,NODE_BASE+(i+1)*0x40 if i<node_count-1 else 0,NODE_BASE+(i-1)*0x40 if i>0 else 0)
        struct.pack_into(">I",nodes,i*0x40+8,RESOURCE+i*0x20)
    c.mem_write(NODE_BASE,bytes(nodes));c.mem_write(RESOURCE,bytes(rng.randbytes(0x200)))
    head=NODE_BASE
    c.mem_write(0x80259EA8,struct.pack(">I",head))
    remove=NODE_BASE+remove_index*0x40
    cleanup=[]
    def service(uc,address,size,user):
        cleanup.append(uc.reg_read(UC_PPC_REG_3));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,service,begin=0x800CEAE8,end=0x800CEAE8)
    c.reg_write(UC_PPC_REG_3,remove)
    c.emu_start(machine.symbols[NAME] if candidate else ADDRESS,STOP,count=100000)
    return (bytes(c.mem_read(NODE_BASE,0x200)),bytes(c.mem_read(0x80259EA8,4)),
        bytes(c.mem_read(RESOURCE,0x200)),cleanup,c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_2),
        c.reg_read(UC_PPC_REG_13),c.reg_read(UC_PPC_REG_LR),
        tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)),
        tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),c.reg_read(UC_PPC_REG_CR)&0x00FFF000)

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol");elf=build(); cases=[(i,count) for count in range(1,9) for i in range(count)]
    for n,(index,count) in enumerate(cases):
        a=execute(dol,elf,False,0xD00C8000+n,index,count);b=execute(dol,elf,True,0xD00C8000+n,index,count)
        if a!=b: raise AssertionError({"case":n,"remove_index":index,"node_count":count,"equal_parts":[a[i]==b[i] for i in range(len(a))],"cleanup_original":a[3],"cleanup_candidate":b[3]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    rep={"status":"passed","name":NAME,"address":ADDRESS,"size":124,"dol_sha1":dol.sha1,"cases":len(cases),
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},
        "dependencies":["OSDisableInterrupts@0x8008B060 and OSRestoreInterrupts@0x8008B088 execute from DOL",
            "resource release helper func_800CEAE8@0x800CEAE8 intercepted identically; pointer argument compared"],
        "scope":"Checks removal of every position from a doubly linked queue of each length 1 through 8, covering head, middle, tail and singleton cases. Compares all node bytes, shared head pointer, resource memory, cleanup pointer, stack/SDA/LR, saved GPR/FPR and preserved CR.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/func_800D00C8.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(rep,indent=2)+"\n");print(f"PASS: {len(cases)} pristine-DOL differential cases")

if __name__=="__main__":main()
