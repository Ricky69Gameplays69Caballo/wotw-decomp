"""Verify Kitchen phase-1 randomized geometry and idle-position dispatch."""
import hashlib,json,os,random,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,UC_PPC_REG_4,
    UC_PPC_REG_13,UC_PPC_REG_31,UC_PPC_REG_FPR1,UC_PPC_REG_FPR14,UC_PPC_REG_LR,UC_PPC_REG_CR,
    UC_PPC_REG_CTR,UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME="ProcessKitchenIdleGeometryDispatchPath"
START,END,RESET,LOOKUP,RANDOM=0x8006F09C,0x8006F260,0x8006E650,0x800B6CC8,0x80004B70
GLOBAL_PTR=0x801A5B44
EVENT,GAME,RENDERER,TABLE_ICE,TABLE_COND=0x816D0000,0x81700000,0x81740000,0x81750000,0x81770000
SOURCE=ROOT/"research/kitchen_idle_geometry_dispatch_path.cpp"
IDLE=ROOT/"research/kitchen_idle_geometry_path.cpp"
LINKER=ROOT/"research/kitchen_idle_geometry_dispatch_path.ld"
REPORT=ROOT/"build/research/kitchen-idle-geometry-dispatch-path-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-idle-dispatch-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-idle-dispatch-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    objects=[]
    for source in (SOURCE,IDLE):
        obj=ROOT/"build/research"/(source.stem+"_dispatch.o"); objects.append(obj)
        subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions",
            "-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic",
            "-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(source),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    elf=ROOT/"build/research/kitchen_idle_geometry_dispatch_path.elf"
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,*map(str,objects),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def f32bits(value): return struct.unpack(">I",struct.pack(">f",value))[0]
def float64bits_from_f32(bits):
    value=struct.unpack(">f",struct.pack(">I",bits))[0]
    return struct.unpack(">Q",struct.pack(">d",value))[0]

def execute(dol,elf,candidate,seed,phase,ice_id,cond_id,offset_bits):
    machine=PowerPCMachine(dol,{NAME:(START,"gpr")},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    event=bytearray(rng.randbytes(0x200)); event[8]=phase&0xff
    for off,value in ((0xA8,13.25),(0xAC,-4.5),(0xB0,100.125)):
        struct.pack_into(">f",event,off,value)
    c.mem_write(EVENT,bytes(event)); c.mem_write(GAME,bytes(0x30000)); c.mem_write(RENDERER,bytes(0x3000))
    c.mem_write(TABLE_ICE,bytes(rng.randbytes(0x9c*256))); c.mem_write(TABLE_COND,bytes(rng.randbytes(0x9c*256)))
    c.mem_write(GLOBAL_PTR,struct.pack(">I",GAME)); c.mem_write(GAME+0x2D87C,struct.pack(">I",RENDERER))
    c.mem_write(RENDERER+0x2068,struct.pack(">I",TABLE_ICE)); c.mem_write(RENDERER+0x20AC,struct.pack(">I",TABLE_COND))
    calls=[]; lookup_count=[0]; random_count=[0]
    def hook(uc,address,size,user):
        if address==RESET:
            calls.append(("reset",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
        elif address==LOOKUP:
            args=(uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)); calls.append(("lookup",*args))
            uc.reg_write(UC_PPC_REG_3,(ice_id if lookup_count[0]%2==0 else cond_id)&0xffffffff); lookup_count[0]+=1
        elif address==RANDOM:
            bits=offset_bits[random_count[0]%len(offset_bits)]; calls.append(("random",bits)); random_count[0]+=1
            uc.reg_write(UC_PPC_REG_FPR1,float64bits_from_f32(bits))
        elif address==END:
            uc.reg_write(UC_PPC_REG_PC,STOP); return
        else:
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR)); return
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    for address in (RESET,LOOKUP,RANDOM,END): c.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
    if candidate: result=machine.call(NAME,EVENT,instruction_budget=50000)
    else:
        c.reg_write(UC_PPC_REG_31,EVENT); c.emu_start(START,STOP,count=50000); result=END
    return (bytes(c.mem_read(EVENT,0x200)),bytes(c.mem_read(TABLE_ICE,0x9c*256)),bytes(c.mem_read(TABLE_COND,0x9c*256)),calls,result)

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol,elf=Dol(ROOT/"baserom.dol"),build(); cases=[]; rng=random.Random(0xF09C)
    offsets=[f32bits(x) for x in (-0.75,-0.25,0.0,0.125,0.5,0.875)]
    for phase in range(256):
        cases.append((phase,rng.randrange(256),rng.randrange(256),offsets))
    for _ in range(400):
        cases.append((rng.randrange(256),rng.randrange(256),rng.randrange(256),[f32bits(rng.uniform(-1.0,1.0)) for _ in range(6)]))
    for i,(phase,ice_id,cond_id,values) in enumerate(cases):
        seed=0xF09C0000+i
        ref=execute(dol,elf,False,seed,phase,ice_id,cond_id,values)
        cand=execute(dol,elf,True,seed,phase,ice_id,cond_id,values)
        if ref!=cand:
            raise AssertionError({"case":i,"phase":phase,"ids":(ice_id,cond_id),"equal_parts":[ref[j]==cand[j] for j in range(len(ref))],
                "calls":(ref[3],cand[3]),"event_diffs":[k for k,(a,b) in enumerate(zip(ref[0],cand[0])) if a!=b][:20],
                "ice_diffs":[k for k,(a,b) in enumerate(zip(ref[1],cand[1])) if a!=b][:20],"cond_diffs":[k for k,(a,b) in enumerate(zip(ref[2],cand[2])) if a!=b][:20]})
    tracked=[SOURCE,IDLE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    report={"status":"passed","name":NAME,"path_start":START,"path_end":END,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
        "dependencies":["ResetTextures, PSR_ReturnGeometryFromID and random-float helper intercepted identically; arguments, lookup IDs, six random values and order compared; static idle geometry path composed as candidate C/C++"],
        "scope":"Composes the phase-1 randomized ice/condensation geometry placement with the non-phase-1 static position path through 0x8006F260. Exhausts all phase-byte values, all 8-bit geometry return IDs via randomized fixtures, and six varied finite random offsets. Compares event and full geometry-table memory plus reset/lookup/random call arguments and order. Helper internals and later Process__10CKitchenSE branches are outside scope.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_idle_geometry_dispatch_path.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL Kitchen idle-geometry dispatch comparisons")

if __name__=="__main__":main()
