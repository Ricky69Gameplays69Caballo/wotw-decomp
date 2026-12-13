"""Differentially verify Kitchen's idle-phase geometry-position block."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_14, UC_PPC_REG_FPR14,
    UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_30, UC_PPC_REG_31)

NAME="ProcessKitchenIdleGeometryPath"
START,END,LOOKUP=0x8006F1C4,0x8006F260,0x800B6CC8
GLOBAL_PTR=0x801A5B44
EVENT,GAME,RENDERER=0x816D0000,0x81700000,0x81730000
ICE_TABLE,CONDENSATION_TABLE=0x81740000,0x81750000
TABLE_SIZE=0x9C*256
ICE_LIST,CONDENSATION_LIST=RENDERER+0x2060,RENDERER+0x20A4
ICE_NAME,CONDENSATION_NAME=0x800F618C,0x800F61C8
SOURCE=ROOT/"research/kitchen_idle_geometry_path.cpp"
LINKER=ROOT/"research/kitchen_idle_geometry_path.ld"
REPORT=ROOT/"build/research/kitchen-idle-geometry-path-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-idle-geometry-zig-global"),
                     ("ZIG_LOCAL_CACHE_DIR","kitchen-idle-geometry-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj=ROOT/"build/research/kitchen_idle_geometry_path.o"; elf=ROOT/"build/research/kitchen_idle_geometry_path.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding",
        "-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize",
        "-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),
        "-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,
        str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,ice_id,condensation_id,coords):
    machine=PowerPCMachine(dol,{NAME:(START,None)},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.mem_write(GAME,bytes(0x30000)); c.mem_write(RENDERER,bytes(0x3000))
    c.mem_write(ICE_TABLE,bytes(rng.randbytes(TABLE_SIZE))); c.mem_write(CONDENSATION_TABLE,bytes(rng.randbytes(TABLE_SIZE)))
    c.mem_write(GLOBAL_PTR,struct.pack(">I",GAME)); c.mem_write(GAME+0x2D87C,struct.pack(">I",RENDERER))
    c.mem_write(RENDERER+0x2060,bytes(8)); c.mem_write(RENDERER+0x2068,struct.pack(">I",ICE_TABLE))
    c.mem_write(RENDERER+0x20A4,bytes(8)); c.mem_write(RENDERER+0x20AC,struct.pack(">I",CONDENSATION_TABLE))
    event=bytearray(rng.randbytes(0xC0))
    for off,value in zip((0xA8,0xAC,0xB0),coords): struct.pack_into(">f",event,off,value)
    c.mem_write(EVENT,bytes(event)); calls=[]; ids=(ice_id,condensation_id)
    def lookup(uc,address,size,user):
        call=len(calls); manager_list=uc.reg_read(UC_PPC_REG_3); name=uc.reg_read(UC_PPC_REG_4)
        calls.append((manager_list,name,ids[call])); uc.reg_write(UC_PPC_REG_3,ids[call]); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,lookup,begin=LOOKUP,end=LOOKUP)
    if candidate:
        c.reg_write(UC_PPC_REG_3,EVENT); c.emu_start(machine.symbols[NAME],STOP,count=50000)
    else:
        c.reg_write(UC_PPC_REG_30,0x801A0000); c.reg_write(UC_PPC_REG_31,EVENT)
        c.emu_start(START,END,count=50000)
    return (bytes(c.mem_read(EVENT,0xC0)),bytes(c.mem_read(ICE_TABLE,TABLE_SIZE)),
        bytes(c.mem_read(CONDENSATION_TABLE,TABLE_SIZE)),calls,
        tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)))

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol,elf=Dol(ROOT/"baserom.dol"),build(); cases=[]; rng=random.Random(0xF1C4)
    vectors=[(0.0,0.0,0.0),(1.0,-1.0,0.5),(-100.25,32768.0,1.0e-4)]
    for idx in range(256): cases.append((idx,(idx*73+19)&0xff,vectors[idx%len(vectors)]))
    for _ in range(192):
        coords=tuple(rng.uniform(-10000.0,10000.0) for _ in range(3))
        cases.append((rng.randrange(256),rng.randrange(256),coords))
    for i,(ice_id,condensation_id,coords) in enumerate(cases):
        seed=0xF1C40000+i
        reference=execute(dol,elf,False,seed,ice_id,condensation_id,coords)
        candidate=execute(dol,elf,True,seed,ice_id,condensation_id,coords)
        if reference!=candidate:
            raise AssertionError({"case":i,"ids":(ice_id,condensation_id),"coords":coords,
                "equal_parts":[a==b for a,b in zip(reference,candidate)],"calls":(reference[3],candidate[3]),
                "ice_diffs":[j for j,(a,b) in enumerate(zip(reference[1],candidate[1])) if a!=b][:16],
                "condensation_diffs":[j for j,(a,b) in enumerate(zip(reference[2],candidate[2])) if a!=b][:16]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    report={"status":"passed","name":NAME,"path_start":START,"path_end":END,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
        "dependencies":["PSR_ReturnGeometryFromID@0x800B6CC8 intercepted identically; geometry-list arguments, resource-name pointers, call order and configured return IDs compared"],
        "scope":"Kitchen idle-phase geometry branch only (DOL 0x8006F1C4-0x8006F260): performs both resource lookups and copies the event XYZ position to the selected ice and condensation records. The mid-function DOL GPR state is not compared against the full candidate function ABI. The remainder of Process__10CKitchenSE and geometry lookup internals are outside this path claim.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_idle_geometry_path.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL Kitchen idle-geometry path comparisons")

if __name__=="__main__": main()
