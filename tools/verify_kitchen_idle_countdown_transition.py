"""Verify Kitchen's idle-to-countdown transition against the pristine DOL."""
import hashlib,json,os,random,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,UC_PPC_REG_4,
    UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_13,UC_PPC_REG_14,UC_PPC_REG_23,
    UC_PPC_REG_30,UC_PPC_REG_31,UC_PPC_REG_FPR14,UC_PPC_REG_LR,UC_PPC_REG_CR,UC_PPC_REG_CTR,
    UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME="ProcessKitchenIdleCountdownTransitionPath"
START,END=0x8006F314,0x8006F674
TIME,CAMERA_ADD,SOUND_START,MUSIC_START=0x80029FF0,0x8002B2E8,0x8007B7F4,0x8007C2F0
GLOBAL_PTR=0x801A5B44
EVENT,GAME,CAMERA,AUDIO=0x816D0000,0x81700000,0x81740000,0x81741000
SOURCE=ROOT/"research/kitchen_idle_countdown_transition.cpp"
LINKER=ROOT/"research/kitchen_idle_countdown_transition.ld"
REPORT=ROOT/"build/research/kitchen-idle-countdown-transition-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-countdown-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-countdown-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj=ROOT/"build/research/kitchen_idle_countdown_transition.o"; elf=ROOT/"build/research/kitchen_idle_countdown_transition.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions",
        "-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic",
        "-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,deadline,now,gate,camera_id,scratch):
    machine=PowerPCMachine(dol,{NAME:(START,None)},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.mem_write(EVENT,bytes(rng.randbytes(0x200))); struct_deadline=struct.pack(">I",deadline&0xffffffff)
    c.mem_write(EVENT+4,struct_deadline); c.mem_write(EVENT+0xDC,bytes([0xC7 if scratch[0] else scratch[1]]))
    c.mem_write(EVENT+0xA8,bytes(rng.randbytes(12)))
    c.mem_write(GAME,bytes(0x30000)); c.mem_write(GAME+0x2D878,struct.pack(">I",CAMERA))
    c.mem_write(GAME+0x2D894,struct.pack(">I",AUDIO)); c.mem_write(GAME+0x2D89C,struct.pack(">I",gate&0xffffffff))
    c.mem_write(GLOBAL_PTR,struct.pack(">I",GAME)); c.mem_write(CAMERA,bytes(0x200)); c.mem_write(AUDIO,bytes(0x200))
    c.mem_write(STACK+0x48,scratch[2]); calls=[]
    def hook(uc,address,size,user):
        if address==TIME:
            calls.append(("time",)); uc.reg_write(UC_PPC_REG_3,now&0xffffffff)
        elif address==CAMERA_ADD:
            args=tuple(uc.reg_read(r) for r in (UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7))
            calls.append(("camera_add",args)); uc.reg_write(UC_PPC_REG_3,camera_id&0xffffffff)
        elif address==SOUND_START:
            calls.append(("sound",tuple(uc.reg_read(r) for r in (UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5))))
        elif address==MUSIC_START:
            calls.append(("music",uc.reg_read(UC_PPC_REG_3)))
        else:
            uc.reg_write(UC_PPC_REG_PC,STOP); return
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    for address in (TIME,CAMERA_ADD,SOUND_START,MUSIC_START,END): c.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
    if candidate:
        c.reg_write(UC_PPC_REG_3,EVENT); c.reg_write(UC_PPC_REG_4,STACK+0x48)
        c.emu_start(machine.symbols[NAME],STOP,count=50000)
    else:
        c.reg_write(UC_PPC_REG_23,0x801A0000); c.reg_write(UC_PPC_REG_30,0x801A0000); c.reg_write(UC_PPC_REG_31,EVENT)
        c.emu_start(START,STOP,count=50000)
    return bytes(c.mem_read(EVENT,0x200)),bytes(c.mem_read(STACK+0x48,12)),calls

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol,elf=Dol(ROOT/"baserom.dol"),build(); cases=[]; rng=random.Random(0xF314)
    for deadline in (0,1,0x7fffffff,0xffffff00,0xffffffff):
        for delta in (-1,0,1):
            now=(deadline+delta)&0xffffffff
            for gate in (0,1,0xffffffff):
                for state in (0,0xC6,0xC7,0xC8,0xff):
                    cases.append((deadline,now,gate,rng.randrange(256),(state==0xC7,state,bytes(rng.randbytes(12)))))
    for _ in range(300):
        deadline=rng.getrandbits(32); now=rng.getrandbits(32); gate=rng.choice((0,1,0xffffffff))
        state=rng.choice((0,0xC6,0xC7,0xC8,0xff))
        cases.append((deadline,now,gate,rng.randrange(256),(state==0xC7,state,bytes(rng.randbytes(12)))))
    for i,(deadline,now,gate,camera_id,scratch) in enumerate(cases):
        seed=0xF3140000+i
        ref=execute(dol,elf,False,seed,deadline,now,gate,camera_id,scratch)
        cand=execute(dol,elf,True,seed,deadline,now,gate,camera_id,scratch)
        if ref!=cand:
            raise AssertionError({"case":i,"deadline":deadline,"now":now,"gate":gate,"camera_id":camera_id,
                "event_diffs":[j for j,(a,b) in enumerate(zip(ref[0],cand[0])) if a!=b][:24],"scratch_equal":ref[1]==cand[1],
                "calls":(ref[2],cand[2])})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    report={"status":"passed","name":NAME,"path_start":START,"path_end":END,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
        "dependencies":["TIME_GetElapsedGameTime, AddControlPoint, StartLevelSound and music-start helper are intercepted identically; arguments, returns and order are compared"],
        "scope":"Kitchen idle-state deadline/global gates, transition into state 1 and 120-tick countdown, optional CCamera control point, level sound and music start. Entry-to-function behavior and the rest of Process__10CKitchenSE are outside this path claim.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_idle_countdown_transition.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL Kitchen idle-transition comparisons")

if __name__=="__main__":main()
