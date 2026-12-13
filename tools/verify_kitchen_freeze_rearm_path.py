"""Differentially verify the Kitchen phase-3 countdown/rearm path."""
import hashlib,json,os,random,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,
    UC_PPC_REG_4,UC_PPC_REG_13,UC_PPC_REG_31,UC_PPC_REG_LR,UC_PPC_REG_CR,
    UC_PPC_REG_CTR,UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME="ProcessKitchenFreezeRearmPath"
START,END=0x8006F5BC,0x8006F674
ELAPSED,RANDOM=0x80029FF0,0x80004C18
FPS_ADDR=0x800FC960
EVENT=0x816D0000
SOURCE=ROOT/"research/kitchen_freeze_rearm_path.cpp"
LINKER=ROOT/"research/kitchen_freeze_rearm_path.ld"
REPORT=ROOT/"build/research/kitchen-freeze-rearm-path-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-rearm-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-rearm-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj=ROOT/"build/research/kitchen_freeze_rearm_path.o"; elf=ROOT/"build/research/kitchen_freeze_rearm_path.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions",
        "-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic",
        "-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,countdown,fps,elapsed,delay):
    machine=PowerPCMachine(dol,{NAME:(START,"gpr")},elf=elf if candidate else None); c=machine.cpu
    rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    event=bytearray(rng.randbytes(0x100)); event[8]=rng.randrange(256); event[9]=countdown&255
    struct.pack_into(">I",event,4,rng.getrandbits(32)); c.mem_write(EVENT,bytes(event)); c.mem_write(FPS_ADDR,struct.pack(">I",fps&0xffffffff))
    calls=[]
    def hook(uc,address,size,user):
        if address==ELAPSED:
            calls.append(("elapsed",)); uc.reg_write(UC_PPC_REG_3,elapsed&0xffffffff)
        elif address==RANDOM:
            args=(uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)); calls.append(("random",*args)); uc.reg_write(UC_PPC_REG_3,delay&0xffffffff)
        elif address==END:
            uc.reg_write(UC_PPC_REG_PC,STOP); return
        else:
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR)); return
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    for address in (ELAPSED,RANDOM,END): c.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
    if candidate: result=machine.call(NAME,EVENT,instruction_budget=50000)
    else:
        c.reg_write(UC_PPC_REG_31,EVENT); c.emu_start(START,STOP,count=50000); result=END
    return bytes(c.mem_read(EVENT,0x100)),calls,result

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol,elf=Dol(ROOT/"baserom.dol"),build(); cases=[]; rng=random.Random(0xF5BC)
    for countdown in range(256):
        for fps in (0,1,30,60,255,0x80000000,0xffffffff):
            cases.append((countdown,fps,rng.getrandbits(32),rng.getrandbits(32)))
    for _ in range(512): cases.append((rng.randrange(256),rng.getrandbits(32),rng.getrandbits(32),rng.getrandbits(32)))
    for i,(countdown,fps,elapsed,delay) in enumerate(cases):
        seed=0xF5BC0000+i
        ref=execute(dol,elf,False,seed,countdown,fps,elapsed,delay)
        cand=execute(dol,elf,True,seed,countdown,fps,elapsed,delay)
        if ref!=cand:
            raise AssertionError({"case":i,"inputs":(countdown,hex(fps),hex(elapsed),hex(delay)),
                "equal_parts":[a==b for a,b in zip(ref,cand)],"calls":(ref[1],cand[1]),
                "event_diffs":[j for j,(a,b) in enumerate(zip(ref[0],cand[0])) if a!=b][:24]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    report={"status":"passed","name":NAME,"path_start":START,"path_end":0x8006F5FC,"cases":len(cases),
        "dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
        "dependencies":["Elapsed-game-time and bounded-random helpers intercepted identically; return values, random bounds, and order compared"],
        "scope":"Phase-3 byte countdown decrement/wrap, expiry phase clear, elapsed-time deadline base, and FPS-scaled random delay bounds. Helper internals and the rest of Process__10CKitchenSE are outside scope.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_freeze_rearm_path.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL Kitchen phase-3 rearm comparisons")

if __name__=="__main__":main()
