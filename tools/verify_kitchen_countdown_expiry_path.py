"""Differentially verify Kitchen's countdown-expiry branch against the DOL."""
import hashlib,json,os,random,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,UC_PPC_REG_4,
    UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9,UC_PPC_REG_13,UC_PPC_REG_14,
    UC_PPC_REG_23,UC_PPC_REG_30,UC_PPC_REG_31,UC_PPC_REG_FPR1,UC_PPC_REG_FPR14,UC_PPC_REG_LR,
    UC_PPC_REG_CR,UC_PPC_REG_CTR,UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME="ProcessKitchenCountdownExpiryPath"
START,END=0x8006F390,0x8006F674
CREATE_EFFECT,STOP_EVENT,START_SOUND,START_MUSIC=0x8004DFCC,0x8007B9D4,0x8007B7F4,0x8007C2F0
GLOBAL_PTR=0x801A5B44
EVENT,GAME,EFFECT_SYSTEM,AUDIO=0x816D0000,0x81700000,0x81740000,0x81750000
SOURCE=ROOT/"research/kitchen_countdown_expiry_path.cpp"
LINKER=ROOT/"research/kitchen_countdown_expiry_path.ld"
REPORT=ROOT/"build/research/kitchen-countdown-expiry-path-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-expiry-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-expiry-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj=ROOT/"build/research/kitchen_countdown_expiry_path.o"; elf=ROOT/"build/research/kitchen_countdown_expiry_path.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions",
        "-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic",
        "-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,counter,handle,scratch):
    machine=PowerPCMachine(dol,{NAME:(START,None)},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    event=bytearray(rng.randbytes(0x200)); event[9]=counter&0xff; struct.pack_into(">I",event,0xBC,handle&0xffffffff)
    c.mem_write(EVENT,bytes(event)); c.mem_write(GAME,bytes(0x30000)); c.mem_write(EFFECT_SYSTEM,bytes(rng.randbytes(0x200)))
    c.mem_write(AUDIO,bytes(0x200)); c.mem_write(GAME+0x2D888,struct.pack(">I",EFFECT_SYSTEM)); c.mem_write(GAME+0x2D894,struct.pack(">I",AUDIO))
    c.mem_write(GLOBAL_PTR,struct.pack(">I",GAME)); c.mem_write(STACK+0x48,scratch)
    calls=[]
    def hook(uc,address,size,user):
        if address==CREATE_EFFECT:
            args=tuple(uc.reg_read(r) for r in (UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9))
            calls.append(("effect",args,uc.reg_read(UC_PPC_REG_FPR1)))
        elif address==STOP_EVENT:
            calls.append(("stop",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
        elif address==START_SOUND:
            calls.append(("sound",tuple(uc.reg_read(r) for r in (UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5))))
        elif address==START_MUSIC:
            calls.append(("music",uc.reg_read(UC_PPC_REG_3)))
        else:
            uc.reg_write(UC_PPC_REG_PC,STOP); return
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    for address in (CREATE_EFFECT,STOP_EVENT,START_SOUND,START_MUSIC,END): c.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
    if candidate:
        c.reg_write(UC_PPC_REG_3,EVENT); c.reg_write(UC_PPC_REG_4,STACK+0x48); c.emu_start(machine.symbols[NAME],STOP,count=50000)
    else:
        c.reg_write(UC_PPC_REG_23,0x801A0000); c.reg_write(UC_PPC_REG_30,0x801A0000); c.reg_write(UC_PPC_REG_31,EVENT)
        c.emu_start(START,STOP,count=50000)
    return (bytes(c.mem_read(EVENT,0x200)),bytes(c.mem_read(EFFECT_SYSTEM,0x200)),bytes(c.mem_read(STACK+0x48,12)),calls)

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol,elf=Dol(ROOT/"baserom.dol"),build(); cases=[]; rng=random.Random(0xF390)
    handles=(0,1,0x81751000,0xffffffff)
    for counter in range(256):
        for handle in handles: cases.append((counter,handle,bytes(rng.randbytes(12))))
    for _ in range(300):
        cases.append((rng.randrange(256),rng.getrandbits(32),bytes(rng.randbytes(12))))
    for i,(counter,handle,scratch) in enumerate(cases):
        seed=0xF3900000+i; ref=execute(dol,elf,False,seed,counter,handle,scratch); cand=execute(dol,elf,True,seed,counter,handle,scratch)
        if ref!=cand:
            raise AssertionError({"case":i,"counter":counter,"handle":hex(handle),"equal_parts":[a==b for a,b in zip(ref,cand)],
                "event_diffs":[j for j,(a,b) in enumerate(zip(ref[0],cand[0])) if a!=b][:24],
                "effect_diffs":[j for j,(a,b) in enumerate(zip(ref[1],cand[1])) if a!=b][:24],"calls":(ref[3],cand[3])})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    report={"status":"passed","name":NAME,"path_start":START,"path_end":END,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
        "dependencies":["CreateEffect, StopEvent, StartLevelSound and music helper intercepted identically; arguments, call order and float scale compared"],
        "scope":"Countdown byte predecrement/wrap, transition to freeze state, effect-system parameter writes and effect call, optional prior-audio stop/reset, level sound and music call. Remainder of Process__10CKitchenSE and dependency internals are outside this path claim.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_countdown_expiry_path.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL Kitchen countdown-expiry comparisons")

if __name__=="__main__":main()
