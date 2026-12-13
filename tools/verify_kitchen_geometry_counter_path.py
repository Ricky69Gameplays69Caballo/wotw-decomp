"""Differentially verify the Kitchen geometry/counter path against pristine DOL."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
    UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_14,
    UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR,
    UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
    UC_PPC_REG_28, UC_PPC_REG_31)

NAME = "ProcessKitchenGeometryCounterPath"
START, EFFECT, PERIODIC_SKIP, SCENE_SKIP = 0x8006EF3C, 0x8006F00C, 0x8006F040, 0x8006F09C
MESH_BEGIN, OBJECTS = 0x800B1B00, 0x800B1EC4
EVENT, GAME, ROWS = 0x816D0000, 0x816D4000, 0x816D8000
GLOBAL_PTR, SCENE = 0x801A5B44, 0x816DC000
SOURCE=ROOT/"research/kitchen_geometry_counter_path.cpp"
LINKER=ROOT/"research/kitchen_geometry_counter_path.ld"
REPORT=ROOT/"build/research/kitchen-geometry-counter-path-verification.json"

def build():
    zig, linker = load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-geometry-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-geometry-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj=ROOT/"build/research/kitchen_geometry_counter_path.o"
    elf=ROOT/"build/research/kitchen_geometry_counter_path.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding",
        "-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize",
        "-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),
        "-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,
        str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,state_bytes,scene_flag,geometry,batches):
    machine=PowerPCMachine(dol,{NAME:(START,"gpr")},elf=elf if candidate else None)
    c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.mem_write(EVENT,state_bytes); c.mem_write(GAME,bytes(0x30000)); c.mem_write(SCENE,bytes(0x200))
    c.mem_write(GLOBAL_PTR,struct.pack(">I",GAME)); c.mem_write(GAME+0x2D888,struct.pack(">I",SCENE))
    c.mem_write(SCENE+0x84,struct.pack(">I",scene_flag)); c.mem_write(GAME+0x1E8,struct.pack(">I",ROWS))
    c.mem_write(ROWS,bytes(rng.randbytes(0x4000)))
    for i in range(256): c.mem_write(ROWS+i*0x9c,struct.pack(">I",ROWS+0x2000+i*4))
    calls=[]; cursor=[0]; step=[0]; route=[0]
    def hooks(uc,address,size,user):
        if address==MESH_BEGIN:
            obj=uc.reg_read(UC_PPC_REG_3); out=uc.reg_read(UC_PPC_REG_4); mode=uc.reg_read(UC_PPC_REG_5)
            calls.append(("begin",obj,mode)); cursor[0]=out; step[0]=0
            uc.mem_write(out,bytes(0x40)); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif address==OBJECTS:
            cur=uc.reg_read(UC_PPC_REG_3); calls.append(("next",))
            if step[0]>=len(batches): uc.reg_write(UC_PPC_REG_3,0)
            else:
                rows=batches[step[0]]; ptr=ROWS+0x3000+step[0]*0x100
                uc.mem_write(cur+0x34,struct.pack(">I",len(rows))); uc.mem_write(cur+0x38,struct.pack(">I",ptr))
                if rows: uc.mem_write(ptr,b"".join(struct.pack(">HH",a&0xffff,b&0xffff) for a,b in rows))
                step[0]+=1; uc.reg_write(UC_PPC_REG_3,1)
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,hooks,begin=MESH_BEGIN,end=MESH_BEGIN)
    c.hook_add(UC_HOOK_CODE,hooks,begin=OBJECTS,end=OBJECTS)
    def stop(uc,address,size,user):
        if not candidate and address in (EFFECT,PERIODIC_SKIP,SCENE_SKIP): route[0]=address; uc.reg_write(UC_PPC_REG_PC,STOP)
    if not candidate: c.hook_add(UC_HOOK_CODE,stop,begin=EFFECT,end=SCENE_SKIP)
    if candidate:
        route[0]=machine.call(NAME,EVENT,GAME,instruction_budget=30000)
    else:
        c.reg_write(UC_PPC_REG_31,EVENT); c.reg_write(UC_PPC_REG_28,STACK+8)
        c.emu_start(START,STOP,count=30000)
    return (route[0] if candidate else route[0],bytes(c.mem_read(EVENT,0x200)),bytes(c.mem_read(ROWS,0x4000)),calls,
        tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)))

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol"); elf=build(); cases=[]; rng=random.Random(0xEFBC)
    flags=(0,1,0xFFFFFFFF)
    phases=(0,1,29,30,58,59,255)
    for flag in flags:
        for phase in phases:
            for geometry in (0,1,7,63,127,255):
                state=bytearray(rng.randbytes(0x200)); state[0x18]=geometry; state[0xD0]=phase
                struct.pack_into(">H",state,0xD8,rng.choice((0,1,0x7fff,0xffd0,0xffff)))
                batches=tuple(tuple((rng.randrange(65536),rng.randrange(65536)) for _ in range(n)) for n in (0,1,4,2))
                cases.append((bytes(state),flag,geometry,batches))
    for _ in range(450):
        state=bytearray(rng.randbytes(0x200)); geometry=rng.randrange(256); state[0x18]=geometry; state[0xD0]=rng.randrange(256)
        struct.pack_into(">H",state,0xD8,rng.randrange(65536))
        batches=tuple(tuple((rng.randrange(65536),rng.randrange(65536)) for _ in range(rng.randrange(7))) for _ in range(rng.randrange(6)))
        cases.append((bytes(state),rng.choice(flags),geometry,batches))
    for i,(state,flag,geometry,batches) in enumerate(cases):
        a=execute(dol,elf,False,0xEFBC0000+i,state,flag,geometry,batches)
        b=execute(dol,elf,True,0xEFBC0000+i,state,flag,geometry,batches)
        if a!=b: raise AssertionError({"case":i,"flag":flag,"geometry":geometry,"equal_parts":[a[j]==b[j] for j in range(len(a))],
            "event_diffs":[(k,a[1][k],b[1][k]) for k in range(len(a[1])) if a[1][k]!=b[1][k]][:20],
            "row_diffs":[(k,a[2][k],b[2][k]) for k in range(len(a[2])) if a[2][k]!=b[2][k]][:20],"calls":(a[3],b[3])})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    rep={"status":"passed","name":NAME,"address":START,"branch_addresses":[EFFECT,PERIODIC_SKIP,SCENE_SKIP],"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
        "dependencies":["func_800B1B00 and func_800B1EC4 intercepted identically; cursor object/mode and traversal order compared"],
        "scope":"Verifies the gate, active geometry cursor traversal, row offset decrement, 60-step phase wrap, 0x30 frame advance and 30-tick effect branch selection. Effect creation and the enclosing Process__10CKitchenSE are not verified.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_geometry_counter_path.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(rep,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL kitchen geometry/counter path comparisons")

if __name__=="__main__": main()
