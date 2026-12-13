"""Compare Kitchen Process water-mesh ping-pong updates with the pristine DOL."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_14, UC_PPC_REG_FPR14,
    UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_31)

NAME, START, END = "ProcessKitchenWaterMeshPath", 0x8006EE38, 0x8006EF3C
MESH_BEGIN, OBJECTS = 0x800B1B00, 0x800B1EC4
EVENT, ROWS = 0x816D0000, 0x816D4000
SOURCE=ROOT/"research/kitchen_water_mesh_path.cpp"
LINKER=ROOT/"research/kitchen_water_mesh_path.ld"
REPORT=ROOT/"build/research/kitchen-water-mesh-path-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-water-mesh-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-water-mesh-zig-local")):
        path=ROOT/"build"/name;path.mkdir(parents=True,exist_ok=True);env[key]=str(path)
    obj,elf=ROOT/"build/research/kitchen_water_mesh_path.o",ROOT/"build/research/kitchen_water_mesh_path.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding",
        "-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize",
        "-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),
        "-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,state_bytes,scenario):
    machine=PowerPCMachine(dol,{NAME:(START,"gpr")},elf=elf if candidate else None);c=machine.cpu;rng=random.Random(seed)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18):c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_2,0x802713A0);c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32));c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32));c.reg_write(UC_PPC_REG_FPSCR,0);c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.mem_write(EVENT,state_bytes);c.mem_write(ROWS,bytes(rng.randbytes(0x4000)))
    calls=[];cursor_addr=[0];mesh_index=[0];step_index=[0]
    def helper(uc,address,size,user):
        if address==MESH_BEGIN:
            obj=uc.reg_read(UC_PPC_REG_3);out=uc.reg_read(UC_PPC_REG_4);mode=uc.reg_read(UC_PPC_REG_5)
            mesh_index[0]=len([1 for call in calls if call[0]=="begin"])
            step_index[0]=0;cursor_addr[0]=out
            calls.append(("begin",obj,mode))
            uc.mem_write(out,bytes(0x40))
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
        if address==OBJECTS:
            cursor=uc.reg_read(UC_PPC_REG_3);calls.append(("next",))
            mesh=mesh_index[0];step=step_index[0]
            batches=scenario[mesh]
            if step>=len(batches):
                uc.reg_write(UC_PPC_REG_3,0)
            else:
                rows=batches[step]
                ptr=ROWS+(mesh*8+step)*0x100
                uc.mem_write(cursor+0x34,struct.pack(">I",len(rows)))
                uc.mem_write(cursor+0x38,struct.pack(">I",ptr))
                encoded=b"".join(struct.pack(">HH",a&0xffff,b&0xffff) for a,b in rows)
                if encoded:uc.mem_write(ptr,encoded)
                step_index[0]=step+1;uc.reg_write(UC_PPC_REG_3,1)
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,helper,begin=MESH_BEGIN,end=MESH_BEGIN)
    c.hook_add(UC_HOOK_CODE,helper,begin=OBJECTS,end=OBJECTS)
    def stop(uc,address,size,user):
        if not candidate and address==END:uc.reg_write(UC_PPC_REG_PC,STOP)
    if not candidate:c.hook_add(UC_HOOK_CODE,stop,begin=END,end=END)
    if not candidate:
        c.reg_write(UC_PPC_REG_31,EVENT);c.reg_write(UC_PPC_REG_0+30,0);c.reg_write(UC_PPC_REG_0+25,0x50)
        c.emu_start(START,STOP,count=30000);route=END
    else:
        route=machine.call(NAME,EVENT,instruction_budget=30000)
    return (route,bytes(c.mem_read(EVENT,0x200)),bytes(c.mem_read(ROWS,0x4000)),calls,
        tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)))

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol");elf=build();cases=[];rng=random.Random(0xEF3C)
    frames=(0,1,2,7,8,15,16,255,256,0x7fff,0xfffe,0xffff)
    reverses=(0,1,2,0xffffffff)
    for frame in frames:
        for reverse in reverses:
            for delta in (0,1,0x7fff,0xffff):
                state=bytearray(rng.randbytes(0x200));struct.pack_into(">H",state,0xc8,frame);struct.pack_into(">I",state,0xcc,reverse)
                struct.pack_into(">HHH",state,0xd2,0x1234,0xfffe,0x8001);struct.pack_into(">H",state,0xda,delta)
                sc=tuple(tuple(tuple((rng.randrange(65536),rng.randrange(65536)) for _ in range(nrows)) for _ in range(nbatches)) for nbatches in (0,1,2,4) for nrows in (0,1,3))
                # The comprehension above yields 12 groups; normalize to three mesh batch lists.
                scenario=tuple(sc[(mesh*4+((frame+reverse)&3)*3)%len(sc)] for mesh in range(3))
                cases.append((bytes(state),scenario))
    for _ in range(384):
        state=bytearray(rng.randbytes(0x200));struct.pack_into(">H",state,0xc8,rng.randrange(65536));struct.pack_into(">I",state,0xcc,rng.choice(reverses))
        for off in (0xd2,0xd4,0xd6,0xda):struct.pack_into(">H",state,off,rng.randrange(65536))
        scenario=tuple(tuple(tuple((rng.randrange(65536),rng.randrange(65536)) for _ in range(rng.randrange(6))) for _ in range(rng.randrange(5))) for _ in range(3))
        cases.append((bytes(state),scenario))
    for n,(state,scenario) in enumerate(cases):
        a=execute(dol,elf,False,0xEF3C0000+n,state,scenario);b=execute(dol,elf,True,0xEF3C0000+n,state,scenario)
        if a!=b:raise AssertionError({"case":n,"state":{k:state[o:o+4].hex() for k,o in (("frame",0xc8),("reverse",0xcc),("mesh0",0xd2),("phase",0xda))},"event_diffs":[(i,a[1][i],b[1][i]) for i in range(len(a[1])) if a[1][i]!=b[1][i]][:32],"row_diffs":[(i,a[2][i],b[2][i]) for i in range(len(a[2])) if a[2][i]!=b[2][i]][:32],"equal_parts":[a[i]==b[i] for i in range(len(a))],"calls_original":a[3],"calls_candidate":b[3]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    rep={"status":"passed","name":NAME,"address":START,"end_address":END,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{"ProcessKitchenWaterMeshPath":len(cases)},"per_function_addresses":{"ProcessKitchenWaterMeshPath":START},
        "dependencies":["func_800B1B00@0x800B1B00 and func_800B1EC4@0x800B1EC4 are intercepted identically; object/cursor order and mode compared"],
        "scope":"Compares the complete kitchen water-mesh update block 0x8006EE38-0x8006EF3C across all three meshes, cursor batches and records; covers frame/reverse boundaries and randomized inputs. The two renderer cursor helpers are controlled identically; their internals are outside this path claim. This is not full Process__10CKitchenSE function verification.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_water_mesh_path.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(rep,indent=2)+"\n");print(f"PASS: {len(cases)} pristine-DOL water-mesh path comparisons")

if __name__=="__main__":main()
