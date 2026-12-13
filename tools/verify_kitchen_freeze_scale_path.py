"""Compare Kitchen freeze-effect interpolation and route with the pristine DOL."""
import hashlib,json,os,random,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,UC_PPC_REG_13,
    UC_PPC_REG_23,UC_PPC_REG_31,UC_PPC_REG_FPR14,UC_PPC_REG_LR,UC_PPC_REG_CR,UC_PPC_REG_CTR,
    UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME="ProcessKitchenFreezeScalePath"
START,TO_EFFECT,TO_STATE=0x8006F450,0x8006F4D0,0x8006F59C
GLOBAL_PTR=0x801A5B44
EVENT,GAME,EFFECT_SYSTEM=0x816D0000,0x81700000,0x81740000
SOURCE=ROOT/"research/kitchen_freeze_scale_path.cpp"
LINKER=ROOT/"research/kitchen_freeze_scale_path.ld"
REPORT=ROOT/"build/research/kitchen-freeze-scale-path-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-freeze-scale-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-freeze-scale-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj=ROOT/"build/research/kitchen_freeze_scale_path.o"; elf=ROOT/"build/research/kitchen_freeze_scale_path.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions",
        "-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic",
        "-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,counter,current,previous):
    machine=PowerPCMachine(dol,{NAME:(START,"gpr")},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    event=bytearray(rng.randbytes(0x200)); event[9]=counter&0xff; c.mem_write(EVENT,bytes(event))
    c.mem_write(GAME,bytes(0x30000)); c.mem_write(GAME+0x2D888,struct.pack(">I",EFFECT_SYSTEM)); c.mem_write(GLOBAL_PTR,struct.pack(">I",GAME))
    fx=bytearray(rng.randbytes(0x200)); struct.pack_into(">f",fx,0x98,current); struct.pack_into(">f",fx,0x9C,previous); c.mem_write(EFFECT_SYSTEM,bytes(fx))
    route=[]
    def stop(uc,address,size,user): route.append(address); uc.reg_write(UC_PPC_REG_PC,STOP)
    if not candidate:
        for addr in (TO_EFFECT,TO_STATE): c.hook_add(UC_HOOK_CODE,stop,begin=addr,end=addr)
        c.reg_write(UC_PPC_REG_23,0x801A0000); c.reg_write(UC_PPC_REG_31,EVENT); c.emu_start(START,STOP,count=30000)
    else:
        c.reg_write(UC_PPC_REG_3,EVENT); result=machine.call(NAME,EVENT,instruction_budget=30000); route=[result]
    return bytes(c.mem_read(EVENT,0x200)),bytes(c.mem_read(EFFECT_SYSTEM,0x200)),route[0]

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol,elf=Dol(ROOT/"baserom.dol"),build(); cases=[]; rng=random.Random(0xF450)
    for counter in range(256):
        for current,previous in ((0.0,0.0),(1.0,-1.0),(0.125,32.0),(100.5,-100.5)):
            cases.append((counter,current,previous))
    for _ in range(256): cases.append((rng.randrange(256),rng.uniform(-200,200),rng.uniform(-200,200)))
    for i,(counter,current,previous) in enumerate(cases):
        seed=0xF4500000+i; ref=execute(dol,elf,False,seed,counter,current,previous); cand=execute(dol,elf,True,seed,counter,current,previous)
        if ref!=cand:
            offsets=[j for j,(a,b) in enumerate(zip(ref[1],cand[1])) if a!=b]
            raise AssertionError({"case":i,"counter":counter,"equal_parts":[ref[k]==cand[k] for k in range(3)],
                "routes":(hex(ref[2]),hex(cand[2])),"effect_diffs":offsets[:20],
                "float_values":{off:(struct.unpack(">f",ref[1][off:off+4])[0],struct.unpack(">f",cand[1][off:off+4])[0]) for off in (0x98,0x9c)}})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    report={"status":"passed","name":NAME,"path_start":START,"branch_addresses":[TO_EFFECT,TO_STATE],"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
        "dependencies":[],"scope":"Freeze-effect current/previous scale update from DOL 0x8006F450-0x8006F4D0, 8-bit phase counter increment/wrap and route selection at counter 0x34. Subsequent transitions and the enclosing Process__10CKitchenSE are excluded.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_freeze_scale_path.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL Kitchen freeze-scale comparisons")

if __name__=="__main__":main()
