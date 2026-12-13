"""Verify Kitchen's freeze phase-52 player/camera transition against the DOL."""
import hashlib,json,os,random,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,UC_PPC_REG_4,
    UC_PPC_REG_5,UC_PPC_REG_13,UC_PPC_REG_23,UC_PPC_REG_31,UC_PPC_REG_FPR14,UC_PPC_REG_LR,
    UC_PPC_REG_CR,UC_PPC_REG_CTR,UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME="ProcessKitchenFreezeCameraTransitionPath"
START,END,REMOVE=0x8006F4D0,0x8006F674,0x8002B37C
GLOBAL_PTR,FPS_GLOBAL=0x801A5B44,0x800FC960
EVENT,GAME,EFFECT_SYSTEM,CAMERA=0x816D0000,0x81700000,0x81770000,0x81780000
PLAYER_COUNT_OFFSET,PLAYER_STRIDE,PLAYER_FLAG_OFFSET=0x2D874,0xB400,0xB8A8
SOURCE=ROOT/"research/kitchen_freeze_camera_transition_path.cpp"
LINKER=ROOT/"research/kitchen_freeze_camera_transition_path.ld"
REPORT=ROOT/"build/research/kitchen-freeze-camera-transition-path-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-camera-transition-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-camera-transition-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj=ROOT/"build/research/kitchen_freeze_camera_transition_path.o"; elf=ROOT/"build/research/kitchen_freeze_camera_transition_path.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions",
        "-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic",
        "-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def player_flag(i): return GAME+i*PLAYER_STRIDE+PLAYER_FLAG_OFFSET

def execute(dol,elf,candidate,seed,fps,active,effects,camera_id):
    machine=PowerPCMachine(dol,{NAME:(START,"gpr")},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    event=bytearray(rng.randbytes(0x200)); event[0xDC]=camera_id&0xff; c.mem_write(EVENT,bytes(event))
    c.mem_write(GAME,bytes(0x30000)); c.mem_write(EFFECT_SYSTEM,bytes(0x200)); c.mem_write(CAMERA,bytes(0x100))
    c.mem_write(GLOBAL_PTR,struct.pack(">I",GAME)); c.mem_write(FPS_GLOBAL,struct.pack(">I",fps&0xffffffff))
    c.mem_write(GAME+PLAYER_COUNT_OFFSET,bytes([len(active)])); c.mem_write(GAME+0x2D878,struct.pack(">I",CAMERA))
    c.mem_write(GAME+0x2D888,struct.pack(">I",EFFECT_SYSTEM))
    for i,(state,fx) in enumerate(zip(active,effects)):
        c.mem_write(player_flag(i),struct.pack(">I",state&0xffffffff))
        c.mem_write(EFFECT_SYSTEM+0x88+i*4,struct.pack(">I",fx&0xffffffff))
    calls=[]; route=[]
    def hook(uc,address,size,user):
        if address==REMOVE:
            args=(uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)); calls.append(args)
        else:
            route.append(address); uc.reg_write(UC_PPC_REG_PC,STOP); return
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,hook,begin=REMOVE,end=REMOVE); c.hook_add(UC_HOOK_CODE,hook,begin=END,end=END)
    if candidate:
        c.reg_write(UC_PPC_REG_3,EVENT); result=machine.call(NAME,EVENT,instruction_budget=50000)
        route=[result]
    else:
        c.reg_write(UC_PPC_REG_3,0x801A0000); c.reg_write(UC_PPC_REG_23,0x801A0000); c.reg_write(UC_PPC_REG_31,EVENT)
        c.emu_start(START,STOP,count=50000)
    player_memory=b"".join(bytes(c.mem_read(player_flag(i),4)) for i in range(len(active)))
    return (bytes(c.mem_read(EVENT,0x200)),bytes(c.mem_read(EFFECT_SYSTEM,0x200)),player_memory,calls,route[0])

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol,elf=Dol(ROOT/"baserom.dol"),build(); cases=[]; rng=random.Random(0xF4D0)
    for n in range(9):
        patterns=[([0]*n,[0]*n),([1]*n,[0]*n),([1]*n,[1]*n),
                  ([i%2 for i in range(n)],[0]*n),([i%2 for i in range(n)],[i%2 for i in range(n)])]
        for active,effects in patterns:
            cases.append((rng.choice((0,1,30,60,255,300)),active,effects,rng.randrange(256)))
        for _ in range(48):
            active=[rng.choice((0,0,1,0x100)) for _ in range(n)]
            effects=[rng.choice((0,0,1,0x8177A000+i*4)) for i in range(n)]
            cases.append((rng.choice((0,1,24,30,60,255)),active,effects,rng.randrange(256)))
    for i,(fps,active,effects,camera_id) in enumerate(cases):
        seed=0xF4D00000+i; ref=execute(dol,elf,False,seed,fps,active,effects,camera_id); cand=execute(dol,elf,True,seed,fps,active,effects,camera_id)
        if ref!=cand:
            raise AssertionError({"case":i,"fps":fps,"active":active,"effects":effects,
                "equal_parts":[ref[j]==cand[j] for j in range(5)],"event_diffs":[j for j,(a,b) in enumerate(zip(ref[0],cand[0])) if a!=b][:20],
                "timer_values":(ref[0][0x0c:0x10].hex(),cand[0][0x0c:0x10].hex()),
                "calls":(ref[3],cand[3]),"routes":(hex(ref[4]),hex(cand[4]))})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    report={"status":"passed","name":NAME,"path_start":START,"path_end":END,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
        "dependencies":["RemoveControlPoint intercepted identically; camera pointer and control-point index compared"],
        "scope":"Freeze phase-52 transition: active-player/effect-record scan, 4x/8x FPS timer choice, optional camera control-point removal and camera flag update. Subsequent phase-4/phase-3 paths and enclosing Process__10CKitchenSE remain outside scope.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_freeze_camera_transition_path.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL Kitchen freeze-camera transition comparisons")

if __name__=="__main__":main()
