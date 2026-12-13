"""Compare the recovered ResetTextures routine to pristine DOL execution."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
    UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_14,
    UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR,
    UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME="ResetTextures__10CKitchenSEb"
ADDRESS=0x8006E650
MESH_BEGIN,OBJECTS=0x800B1B00,0x800B1EC4
EVENT,GAME,GEOMETRY,ROWS=0x816D0000,0x816D4000,0x81700000,0x81710000
GLOBAL_PTR=0x801A5B44
SOURCE=ROOT/"research/kitchen_reset_textures_candidate.cpp"
LINKER=ROOT/"research/kitchen_reset_textures_candidate.ld"
REPORT=ROOT/"build/research/kitchen-reset-textures-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-reset-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-reset-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj=ROOT/"build/research/kitchen_reset_textures_candidate.o"
    elf=ROOT/"build/research/kitchen_reset_textures_candidate.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding",
        "-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize",
        "-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),
        "-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,
        str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def function_body(path):
    source=path.read_text(encoding="utf-8")
    marker="void ResetTextures__10CKitchenSEb(void *this_ptr, u8 flag) {"
    start=source.index(marker); brace=source.index("{",start); depth=0
    for i in range(brace,len(source)):
        if source[i]=="{": depth+=1
        elif source[i]=="}":
            depth-=1
            if depth==0: return source[start:i+1]
    raise ValueError(f"unterminated function in {path}")

def execute(dol,elf,candidate,seed,state_bytes,flag,groups):
    machine=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None)
    c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.mem_write(EVENT,state_bytes); c.mem_write(GAME,bytes(0x400)); c.mem_write(GEOMETRY,bytes(256*0x9C))
    c.mem_write(ROWS,bytes(rng.randbytes(0x8000))); c.mem_write(GLOBAL_PTR,struct.pack(">I",GAME))
    c.mem_write(GAME+0x1E8,struct.pack(">I",GEOMETRY))
    for i in range(256): c.mem_write(GEOMETRY+i*0x9C,struct.pack(">I",0x81750000+i*0x100))
    calls=[]; group_index=[-1]; step=[0]
    def helper(uc,address,size,user):
        if address==MESH_BEGIN:
            obj=uc.reg_read(UC_PPC_REG_3); cursor=uc.reg_read(UC_PPC_REG_4); mode=uc.reg_read(UC_PPC_REG_5)
            group_index[0]+=1; step[0]=0; calls.append(("begin",obj,mode)); uc.mem_write(cursor,bytes(0x40))
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif address==OBJECTS:
            cursor=uc.reg_read(UC_PPC_REG_3); calls.append(("next",))
            batches=groups[group_index[0]] if group_index[0]<len(groups) else ()
            if step[0]>=len(batches): uc.reg_write(UC_PPC_REG_3,0)
            else:
                rows=batches[step[0]]; ptr=ROWS+0x1000+group_index[0]*0x1000+step[0]*0x100
                uc.mem_write(cursor+0x34,struct.pack(">I",len(rows))); uc.mem_write(cursor+0x38,struct.pack(">I",ptr))
                if rows: uc.mem_write(ptr,b"".join(struct.pack(">HH",x&0xffff,y&0xffff) for x,y in rows))
                step[0]+=1; uc.reg_write(UC_PPC_REG_3,1)
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,helper,begin=MESH_BEGIN,end=MESH_BEGIN)
    c.hook_add(UC_HOOK_CODE,helper,begin=OBJECTS,end=OBJECTS)
    c.reg_write(UC_PPC_REG_3,EVENT); c.reg_write(UC_PPC_REG_4,flag)
    c.emu_start(machine.symbols[NAME] if candidate else ADDRESS,STOP,count=50000)
    return (bytes(c.mem_read(EVENT,0x200)),bytes(c.mem_read(ROWS,0x8000)),calls,
        tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)),
        tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),
        tuple(c.reg_read(r) for r in (UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_13,UC_PPC_REG_LR)))

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    if function_body(ROOT/"research/environment_candidates.cpp") != function_body(SOURCE):
        raise RuntimeError("isolated verifier candidate differs from the routine integrated in environment_candidates.cpp")
    dol=Dol(ROOT/"baserom.dol"); elf=build(); cases=[]; rng=random.Random(0xE650)
    boundaries=(0,1,0x4FFF,0x5000,0x5001,0x5FFF,0x6000,0x6001,0x7FFF,0xFFFF)
    for flag in (0,1):
        for a,b,d in ((x,y,z) for x in boundaries for y,z in ((0,0),(0x5000,0x6000),(0x5001,0x6001),(0xFFFF,0xFFFF))):
            for frame in (0,0x2FFE,0x3000,0x3002,0xFFFF):
                state=bytearray(rng.randbytes(0x200)); struct.pack_into(">HHHH",state,0xD2,a,b,d,frame)
                state[0x18]=rng.randrange(256)
                batches=tuple(tuple(tuple((rng.randrange(65536),rng.randrange(65536)) for _ in range(n)) for n in (0,1,4)) for _ in range(5))
                cases.append((bytes(state),flag,batches))
    for _ in range(320):
        state=bytearray(rng.randbytes(0x200)); state[0x18]=rng.randrange(256)
        for off in (0xD2,0xD4,0xD6,0xD8,0xDA): struct.pack_into(">H",state,off,rng.choice(boundaries) if rng.random()<0.5 else rng.randrange(65536))
        batches=tuple(tuple(tuple((rng.randrange(65536),rng.randrange(65536)) for _ in range(rng.randrange(7))) for _ in range(rng.randrange(5))) for _ in range(5))
        cases.append((bytes(state),rng.randrange(2),batches))
    for n,(state,flag,groups) in enumerate(cases):
        a=execute(dol,elf,False,0xE6500000+n,state,flag,groups); b=execute(dol,elf,True,0xE6500000+n,state,flag,groups)
        if a!=b: raise AssertionError({"case":n,"flag":flag,"event_diffs":[(i,a[0][i],b[0][i]) for i in range(len(a[0])) if a[0][i]!=b[0][i]][:24],
            "row_diffs":[(i,a[1][i],b[1][i]) for i in range(len(a[1])) if a[1][i]!=b[1][i]][:24],"equal_parts":[a[i]==b[i] for i in range(len(a))],"calls":(a[2],b[2])})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"research/environment_candidates.cpp",ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    rep={"status":"passed","name":NAME,"address":ADDRESS,"size":520,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},
        "dependencies":["func_800B1B00 and func_800B1EC4 intercepted identically; object/mode, cursor traversal and call order compared"],
        "scope":"Full 520-byte ResetTextures function behavior on tested flag, texture threshold, animation-frame and cursor batches. Helper internals are outside scope.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_reset_textures_candidate.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(rep,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL ResetTextures comparisons")

if __name__=="__main__": main()
