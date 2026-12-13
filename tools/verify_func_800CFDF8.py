"""Differentially verify animation context processing and queueing against DOL."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3,
    UC_PPC_REG_13, UC_PPC_REG_14, UC_PPC_REG_FPR1, UC_PPC_REG_FPR14, UC_PPC_REG_LR,
    UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME, ADDRESS = "func_800CFDF8", 0x800CFDF8
CONTEXT, OBJECT, NODES, PREVIOUS = 0x816D8000, 0x816D9000, 0x816DA000, 0x816DC000
SOURCE = ROOT / "research/func_800CFDF8_candidates.cpp"
LINKER = ROOT / "research/func_800CFDF8.ld"
REPORT = ROOT / "build/research/func-800CFDF8-verification.json"

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "cfdf8-zig-global"), ("ZIG_LOCAL_CACHE_DIR", "cfdf8-zig-local")):
        path=ROOT/"build"/dirname; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj, elf = ROOT/"build/research/func_800CFDF8.o", ROOT/"build/research/func_800CFDF8.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding",
        "-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize",
        "-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),
        "-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,
        str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def fixture(seed,kinds,previous):
    rng=random.Random(seed); ctx=bytearray(rng.randbytes(0x40)); obj=bytearray(rng.randbytes(0x300))
    nodes=[bytearray(rng.randbytes(0x40)) for _ in kinds]
    struct.pack_into(">I",ctx,8,OBJECT); struct.pack_into(">f",ctx,0x0C,0.75)
    struct.pack_into(">I",ctx,0x10,NODES if nodes else 0); struct.pack_into(">I",obj,0x18,0)
    table=b"".join(struct.pack(">f",v) for v in (0.0,0.25,0.5,0.75,1.0,-0.5,1.25,2.0))
    for i,node in enumerate(nodes):
        struct.pack_into(">II",node,0,NODES+(i+1)*0x40 if i+1<len(nodes) else 0,kinds[i])
        struct.pack_into(">fff",node,8,0.4,-0.7,0.5); struct.pack_into(">I",node,0x18,1 if kinds[i] in (1,17) else 0)
        struct.pack_into(">I",node,0x28,0x00018000+(i<<12)); struct.pack_into(">f",node,0x24,0.35+i*0.1)
        if kinds[i]==1: struct.pack_into(">ff",node,8,1.2,-2.4)
        if kinds[i]==17: struct.pack_into(">III",node,8,1,0,1)
    prev=bytearray(rng.randbytes(0x10)); struct.pack_into(">II",prev,0,0,0x12345678)
    return bytes(ctx),bytes(obj),b"".join(nodes) or bytes(0x40),table,bytes(prev)

def execute(dol,elf,candidate,seed,kinds,mode,previous):
    machine=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    ctx,obj,nodes,table,prev=fixture(seed,kinds,previous)
    c.mem_write(CONTEXT,ctx); c.mem_write(OBJECT,obj); c.mem_write(NODES,nodes); c.mem_write(0x816DB000,table)
    c.mem_write(PREVIOUS,prev); c.mem_write(0x80259EA0,struct.pack(">I",mode))
    c.mem_write(0x80259EA8,struct.pack(">I",PREVIOUS if previous else 0))
    c.mem_write(0x80243580,bytes(0x60)); calls=[]
    def service(uc,address,size,user):
        calls.append((address,tuple(uc.reg_read(UC_PPC_REG_3+i) for i in range(8)),uc.reg_read(UC_PPC_REG_FPR1)))
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    for address in (0x800CCBD0,0x800CCA64,0x800CCEEC,0x800CCC34,0x800CDC6C):
        c.hook_add(UC_HOOK_CODE,service,begin=address,end=address)
    c.reg_write(UC_PPC_REG_3,CONTEXT)
    try: c.emu_start(machine.symbols[NAME] if candidate else ADDRESS,STOP,count=500000)
    except Exception as exc: raise RuntimeError(f"execution failed at {c.reg_read(UC_PPC_REG_PC):#x}; candidate={candidate}") from exc
    gprs=tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)); fprs=tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18))
    return (bytes(c.mem_read(CONTEXT,0x40)),bytes(c.mem_read(OBJECT,0x300)),bytes(c.mem_read(NODES,len(nodes))),
        bytes(c.mem_read(PREVIOUS,0x10)),bytes(c.mem_read(0x80259EA0,0x10)),bytes(c.mem_read(0x80243580,0x60)),calls,
        c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_2),c.reg_read(UC_PPC_REG_13),c.reg_read(UC_PPC_REG_LR),gprs,fprs,
        c.reg_read(UC_PPC_REG_CR)&0x00FFF000)

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol"); elf=build()
    cases=[([kind],mode,prev) for kind in range(18) for mode in (0,3) for prev in (False,True)]
    cases += [([1,2,3,5,7,8,11,14,17],3,False),([17,16,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1],0,True),
              ([99,0,18],0,False)]
    for n,(kinds,mode,previous) in enumerate(cases):
        a=execute(dol,elf,False,0xCFDF8000+n,kinds,mode,previous); b=execute(dol,elf,True,0xCFDF8000+n,kinds,mode,previous)
        if a!=b: raise AssertionError({"case":n,"kinds":kinds,"mode":mode,"previous":previous,
            "equal_parts":[a[i]==b[i] for i in range(len(a))],"calls_original":a[6],"calls_candidate":b[6]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    rep={"status":"passed","name":NAME,"address":ADDRESS,"size":720,"dol_sha1":dol.sha1,"cases":len(cases),
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},
        "dependencies":["channel mapping and conversion helpers at 0x800D04FC, 0x800D0654, 0x800D0774, 0x800D08F8",
            "renderer initialization/update and event services at 0x800CCBD0, 0x800CCA64, 0x800CCEEC, 0x800CCC34, 0x800CDC6C are intercepted identically; GPR/FPR call arguments are compared",
            "OS interrupt helpers at 0x8008B060 and 0x8008B088 execute from DOL"],
        "scope":"Runs all 18 channel types in modes 0 and 3 with null and non-null queue heads, plus mixed and unknown lists. Compares full context/object/nodes, previous queue node, SDA globals, renderer/event service arguments, output table, stack/SDA/LR, saved GPR/FPR and CR. Existing channel and conversion helpers and OS interrupt routines execute from pristine DOL in both runs.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/func_800CFDF8.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(rep,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL differential cases")

if __name__=="__main__": main()
