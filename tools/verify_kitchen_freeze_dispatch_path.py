"""Verify the composed Kitchen freeze-scale counter and continuation branches."""
import hashlib,json,os,random,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,UC_PPC_REG_4,
    UC_PPC_REG_13,UC_PPC_REG_23,UC_PPC_REG_31,UC_PPC_REG_FPR14,UC_PPC_REG_LR,UC_PPC_REG_CR,
    UC_PPC_REG_CTR,UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME="ProcessKitchenFreezeDispatchPath"
START,END,REMOVE=0x8006F450,0x8006F674,0x8002B37C
GLOBAL_PTR,FPS_GLOBAL=0x801A5B44,0x800FC960
EVENT,GAME,EFFECT_SYSTEM,CAMERA=0x816D0000,0x81700000,0x81770000,0x81780000
PLAYER_COUNT_OFFSET,PLAYER_STRIDE,PLAYER_FLAG_OFFSET=0x2D874,0xB400,0xB8A8
SOURCE=ROOT/"research/kitchen_freeze_dispatch_path.cpp"
SCALE=ROOT/"research/kitchen_freeze_scale_path.cpp"
CAMERA_SOURCE=ROOT/"research/kitchen_freeze_camera_transition_path.cpp"
LINKER=ROOT/"research/kitchen_freeze_dispatch_path.ld"
REPORT=ROOT/"build/research/kitchen-freeze-dispatch-path-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-freeze-dispatch-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-freeze-dispatch-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    sources=[SOURCE,SCALE,CAMERA_SOURCE]
    objects=[]
    for source in sources:
        obj=ROOT/"build/research"/(source.stem+"_dispatch.o"); objects.append(obj)
        subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions",
            "-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic",
            "-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(source),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    elf=ROOT/"build/research/kitchen_freeze_dispatch_path.elf"
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,*map(str,objects),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def player_flag(i): return GAME+i*PLAYER_STRIDE+PLAYER_FLAG_OFFSET

def execute(dol,elf,candidate,seed,counter,fps,active,effects,camera_id,effect_gate):
    machine=PowerPCMachine(dol,{NAME:(START,"gpr")},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    event=bytearray(rng.randbytes(0x200)); event[9]=counter&0xff; event[0xDC]=camera_id&0xff
    c.mem_write(EVENT,bytes(event)); c.mem_write(GAME,bytes(0x30000)); c.mem_write(EFFECT_SYSTEM,bytes(rng.randbytes(0x200))); c.mem_write(CAMERA,bytes(0x100))
    c.mem_write(EFFECT_SYSTEM+0x84,struct.pack(">I",effect_gate&0xffffffff))
    c.mem_write(GLOBAL_PTR,struct.pack(">I",GAME)); c.mem_write(FPS_GLOBAL,struct.pack(">I",fps&0xffffffff))
    c.mem_write(GAME+PLAYER_COUNT_OFFSET,bytes([len(active)])); c.mem_write(GAME+0x2D878,struct.pack(">I",CAMERA)); c.mem_write(GAME+0x2D888,struct.pack(">I",EFFECT_SYSTEM))
    for i,(state,fx) in enumerate(zip(active,effects)):
        c.mem_write(player_flag(i),struct.pack(">I",state&0xffffffff)); c.mem_write(EFFECT_SYSTEM+0x88+i*4,struct.pack(">I",fx&0xffffffff))
    calls=[]
    def hook(uc,address,size,user):
        if address==REMOVE:
            calls.append((uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
        else:
            uc.reg_write(UC_PPC_REG_PC,STOP); return
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,hook,begin=REMOVE,end=REMOVE); c.hook_add(UC_HOOK_CODE,hook,begin=END,end=END)
    if candidate:
        result=machine.call(NAME,EVENT,instruction_budget=100000)
    else:
        c.reg_write(UC_PPC_REG_3,0x801A0000); c.reg_write(UC_PPC_REG_23,0x801A0000); c.reg_write(UC_PPC_REG_31,EVENT)
        c.emu_start(START,STOP,count=100000); result=END
    player_memory=b"".join(bytes(c.mem_read(player_flag(i),4)) for i in range(len(active)))
    return (bytes(c.mem_read(EVENT,0x200)),bytes(c.mem_read(EFFECT_SYSTEM,0x200)),player_memory,calls,result)

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol,elf=Dol(ROOT/"baserom.dol"),build(); cases=[]; rng=random.Random(0xF450)
    for counter in range(256):
        for _ in range(5):
            n=rng.randrange(9); active=[rng.choice((0,0,1,0x100)) for _ in range(n)]
            effects=[rng.choice((0,0,1,0x8177A000+i*4)) for i in range(n)]
            cases.append((counter,rng.choice((0,1,24,30,60,255,0xffffffff)),active,effects,rng.randrange(256),rng.getrandbits(32)))
    for i,(counter,fps,active,effects,camera_id,effect_gate) in enumerate(cases):
        seed=0xF4500000+i
        ref=execute(dol,elf,False,seed,counter,fps,active,effects,camera_id,effect_gate)
        cand=execute(dol,elf,True,seed,counter,fps,active,effects,camera_id,effect_gate)
        if ref!=cand:
            raise AssertionError({"case":i,"counter":counter,"fps":fps,"active":active,"effects":effects,
                "equal_parts":[ref[j]==cand[j] for j in range(len(ref))],"event_diffs":[j for j,(a,b) in enumerate(zip(ref[0],cand[0])) if a!=b][:20],
                "effect_diffs":[j for j,(a,b) in enumerate(zip(ref[1],cand[1])) if a!=b][:20],"calls":(ref[3],cand[3]),"routes":(hex(ref[4]),hex(cand[4]))})
    tracked=[SOURCE,SCALE,CAMERA_SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    report={"status":"passed","name":NAME,"path_start":START,"path_end":END,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
        "dependencies":["Freeze-scale path composed as candidate C/C++; freeze phase-52 player/camera path composed as candidate C/C++; RemoveControlPoint intercepted identically"],
        "scope":"Composes phase-2 scale interpolation/counter increment with both continuations: the phase-52 active-player/timer/camera transition and the phase-26 effect gate. Exhausts all input counter bytes and varies FPS, player/effect records, camera ID and prior effect gate. Helper internals and the full enclosing Process__10CKitchenSE remain outside scope.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_freeze_dispatch_path.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL composed Kitchen freeze-dispatch comparisons")

if __name__=="__main__":main()
