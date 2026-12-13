"""Verify the composed Kitchen geometry prelude and phase 0-4 dispatch."""
import hashlib,json,os,random,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,UC_PPC_REG_4,
    UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9,UC_PPC_REG_13,UC_PPC_REG_23,
    UC_PPC_REG_28,UC_PPC_REG_31,UC_PPC_REG_FPR1,UC_PPC_REG_FPR14,UC_PPC_REG_LR,UC_PPC_REG_CR,
    UC_PPC_REG_CTR,UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME="ProcessKitchenStateDispatchPath"
START,END=0x8006F09C,0x8006F674
RESET,LOOKUP,RANDOM=0x8006E650,0x800B6CC8,0x80004B70
UNFREEZE,TIME,BOUNDED=0x8003BBE0,0x80029FF0,0x80004C18
ADD_CAMERA,REMOVE_CAMERA=0x8002B2E8,0x8002B37C
CREATE_EFFECT,STOP_EVENT,START_SOUND,STOP_MUSIC,START_MUSIC=0x8004DFCC,0x8007B9D4,0x8007B7F4,0x8007C274,0x8007C2F0
GLOBAL_PTR,FPS_GLOBAL=0x801A5B44,0x800FC960
EVENT,GAME,RENDERER,TABLE_ICE,TABLE_COND=0x816D0000,0x81800000,0x81880000,0x81890000,0x818A0000
EFFECT_SYSTEM,CAMERA,AUDIO=0x818B0000,0x818C0000,0x818D0000
PLAYER_COUNT_OFFSET,PLAYER_STRIDE,PLAYER_FLAG_OFFSET=0x2D874,0xB400,0xB8A8
SOURCE=ROOT/"research/kitchen_process_state_dispatch_path.cpp"
LINKER=ROOT/"research/kitchen_process_state_dispatch_path.ld"
SOURCES=["kitchen_idle_geometry_dispatch_path.cpp","kitchen_idle_geometry_path.cpp","kitchen_thaw_players_path.cpp",
    "kitchen_idle_countdown_transition.cpp","kitchen_countdown_expiry_path.cpp","kitchen_freeze_dispatch_path.cpp",
    "kitchen_freeze_scale_path.cpp","kitchen_freeze_camera_transition_path.cpp","kitchen_freeze_rearm_path.cpp",
    "kitchen_freeze_delay_expiry_path.cpp"]
REPORT=ROOT/"build/research/kitchen-process-state-dispatch-path-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-state-dispatch-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-state-dispatch-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    sources=[SOURCE]+[ROOT/"research"/name for name in SOURCES]; objects=[]
    for source in sources:
        obj=ROOT/"build/research"/(source.stem+"_state_dispatch.o"); objects.append(obj)
        subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions",
            "-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic",
            "-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(source),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    elf=ROOT/"build/research/kitchen_process_state_dispatch_path.elf"
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,*map(str,objects),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def float32_bits(value): return struct.unpack(">I",struct.pack(">f",value))[0]
def f32_to_fpr(bits):
    value=struct.unpack(">f",struct.pack(">I",bits))[0]
    return struct.unpack(">Q",struct.pack(">d",value))[0]

def execute(dol,elf,candidate,seed,state,fixture):
    machine=PowerPCMachine(dol,{NAME:(START,"gpr")},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.mem_write(EVENT,state); c.mem_write(GAME,bytes(0x30000)); c.mem_write(RENDERER,bytes(0x3000))
    c.mem_write(TABLE_ICE,bytes(rng.randbytes(0x9c*256))); c.mem_write(TABLE_COND,bytes(rng.randbytes(0x9c*256)))
    c.mem_write(EFFECT_SYSTEM,bytes(rng.randbytes(0x300))); c.mem_write(CAMERA,bytes(0x200)); c.mem_write(AUDIO,bytes(0x200))
    c.mem_write(GLOBAL_PTR,struct.pack(">I",GAME)); c.mem_write(FPS_GLOBAL,struct.pack(">I",fixture["fps"]&0xffffffff))
    c.mem_write(GAME+0x2D87C,struct.pack(">I",RENDERER)); c.mem_write(GAME+0x2D878,struct.pack(">I",CAMERA))
    c.mem_write(GAME+0x2D888,struct.pack(">I",EFFECT_SYSTEM)); c.mem_write(GAME+0x2D894,struct.pack(">I",AUDIO))
    c.mem_write(GAME+0x2D89C,struct.pack(">I",fixture["gate"]&0xffffffff)); c.mem_write(GAME+PLAYER_COUNT_OFFSET,bytes([len(fixture["players"])]))
    c.mem_write(RENDERER+0x2068,struct.pack(">I",TABLE_ICE)); c.mem_write(RENDERER+0x20AC,struct.pack(">I",TABLE_COND))
    c.mem_write(EFFECT_SYSTEM+0x84,struct.pack(">I",fixture["effect_gate"]&0xffffffff))
    for i,(active,effect) in enumerate(fixture["players"]):
        c.mem_write(GAME+i*PLAYER_STRIDE+PLAYER_FLAG_OFFSET,struct.pack(">I",active&0xffffffff))
        c.mem_write(GAME+i*PLAYER_STRIDE+0xE5C,struct.pack(">I",0x817C0000+i*0x100))
        c.mem_write(EFFECT_SYSTEM+0x88+i*4,struct.pack(">I",effect&0xffffffff))
    c.mem_write(STACK+0x48,bytes(fixture["scratch"]))
    calls=[]; lookup_n=[0]; random_n=[0]; time_n=[0]
    random_bits=fixture["offsets"]
    def hook(uc,address,size,user):
        if address==RESET:
            calls.append(("reset",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
        elif address==LOOKUP:
            args=(uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)); calls.append(("lookup",*args))
            ids=fixture["ids"]; uc.reg_write(UC_PPC_REG_3,ids[lookup_n[0]%len(ids)]); lookup_n[0]+=1
        elif address==RANDOM:
            bits=random_bits[random_n[0]%len(random_bits)]; calls.append(("random",bits)); random_n[0]+=1
            uc.reg_write(UC_PPC_REG_FPR1,f32_to_fpr(bits))
        elif address==UNFREEZE:
            calls.append(("unfreeze",uc.reg_read(UC_PPC_REG_3)))
        elif address==TIME:
            value=fixture["times"][time_n[0]%len(fixture["times"])]; calls.append(("time",value)); time_n[0]+=1
            uc.reg_write(UC_PPC_REG_3,value&0xffffffff)
        elif address==BOUNDED:
            args=(uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)); calls.append(("bounded",*args))
            uc.reg_write(UC_PPC_REG_3,fixture["delay"]&0xffffffff)
        elif address==ADD_CAMERA:
            args=tuple(uc.reg_read(r) for r in (UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7))
            calls.append(("add_camera",*args)); uc.reg_write(UC_PPC_REG_3,fixture["camera_id"]&0xffffffff)
        elif address==REMOVE_CAMERA:
            calls.append(("remove_camera",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
        elif address==CREATE_EFFECT:
            args=tuple(uc.reg_read(r) for r in (UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9))
            calls.append(("create_effect",args,uc.reg_read(UC_PPC_REG_FPR1)))
        elif address==STOP_EVENT:
            calls.append(("stop_event",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
        elif address==START_SOUND:
            calls.append(("start_sound",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),uc.reg_read(UC_PPC_REG_5)))
        elif address==STOP_MUSIC:
            calls.append(("stop_music",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
        elif address==START_MUSIC:
            calls.append(("start_music",uc.reg_read(UC_PPC_REG_3)))
        elif address==END:
            uc.reg_write(UC_PPC_REG_PC,STOP); return
        else:
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR)); return
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    addresses=(RESET,LOOKUP,RANDOM,UNFREEZE,TIME,BOUNDED,ADD_CAMERA,REMOVE_CAMERA,CREATE_EFFECT,STOP_EVENT,START_SOUND,STOP_MUSIC,START_MUSIC,END)
    for address in addresses: c.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
    if candidate: result=machine.call(NAME,EVENT,STACK+0x48,instruction_budget=150000)
    else:
        c.reg_write(UC_PPC_REG_23,0x801A0000); c.reg_write(UC_PPC_REG_31,EVENT); c.emu_start(START,STOP,count=150000); result=END
    return (bytes(c.mem_read(EVENT,0x200)),bytes(c.mem_read(EFFECT_SYSTEM,0x300)),
        bytes(c.mem_read(TABLE_ICE,0x9c*256)),bytes(c.mem_read(TABLE_COND,0x9c*256)),
        bytes(c.mem_read(GAME+0x2D878,0x30)),bytes(c.mem_read(CAMERA,0x200)),bytes(c.mem_read(AUDIO,0x200)),calls,result)

def make_state(phase,rng):
    state=bytearray(rng.randbytes(0x200)); state[8]=phase&0xff; state[9]=rng.choice((0,1,2,51,52,0x77,0x78,0xff))
    for off,value in ((4,rng.choice((0,0x100,0xffffffff))),): struct.pack_into(">I",state,off,value)
    for off,value in ((0xA8,2.5),(0xAC,-3.25),(0xB0,10.0)): struct.pack_into(">f",state,off,value)
    struct.pack_into(">I",state,0xBC,rng.choice((0,1,0x817B0100)))
    state[0xDC]=rng.choice((0,0xC7,4))
    return bytes(state)

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol,elf=Dol(ROOT/"baserom.dol"),build(); rng=random.Random(0xF09C); cases=[]
    offsets=[float32_bits(v) for v in (-0.75,-0.25,0.0,0.125,0.5,0.875)]
    for phase in range(256):
        for timer in (0,1,2,0x34,0x77,0x78,0xff):
            state=bytearray(make_state(phase,rng)); state[9]=timer
            cases.append((bytes(state),{"fps":rng.choice((0,1,30,60,255)),"gate":rng.choice((0,0,1),),"effect_gate":rng.getrandbits(32),
                "players":[(rng.choice((0,1,0x100)),rng.choice((0,1))) for _ in range(rng.randrange(5))],"scratch":bytes(rng.randbytes(0x20)),
                "ids":[rng.randrange(256),rng.randrange(256)],"offsets":offsets,"times":[rng.choice((0,0x100,0xffffffff))],"delay":rng.getrandbits(32),"camera_id":rng.randrange(256)}))
    for _ in range(256):
        phase=rng.choice((0,1,2,3,4,5,0x31,0x32,0x33,0x34)); state=make_state(phase,rng)
        fixture={"fps":rng.getrandbits(32),"gate":rng.choice((0,1,0xffffffff)),"effect_gate":rng.getrandbits(32),
            "players":[(rng.choice((0,0,1,0x100)),rng.choice((0,0,1))) for _ in range(rng.randrange(9))],"scratch":bytes(rng.randbytes(0x20)),
            "ids":[rng.randrange(256),rng.randrange(256)],"offsets":[float32_bits(rng.uniform(-1,1)) for _ in range(6)],
            "times":[rng.getrandbits(32)],"delay":rng.getrandbits(32),"camera_id":rng.randrange(256)}
        cases.append((state,fixture))
    for i,(state,fixture) in enumerate(cases):
        seed=0xF09C0000+i; ref=execute(dol,elf,False,seed,state,fixture); cand=execute(dol,elf,True,seed,state,fixture)
        if ref!=cand:
            raise AssertionError({"case":i,"phase":state[8],"timer":state[9],"fixture":fixture,
                "equal_parts":[ref[j]==cand[j] for j in range(len(ref))],"calls":(ref[7],cand[7]),
                "event_diffs":[k for k,(a,b) in enumerate(zip(ref[0],cand[0])) if a!=b][:16],
                "effect_diffs":[k for k,(a,b) in enumerate(zip(ref[1],cand[1])) if a!=b][:16]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]+[ROOT/"research"/name for name in SOURCES]
    report={"status":"passed","name":NAME,"path_start":START,"path_end":END,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
        "dependencies":["Ten recovered Kitchen path candidates composed as C/C++; engine, RNG, renderer lookup, camera, sound/music, effect and unfreeze helpers intercepted identically with arguments/order compared"],
        "scope":"Composes the Kitchen phase-1 randomized or non-phase-1 static geometry prelude, active-player unfreeze scan, and phase 0-4 state dispatch through the common Process exit at 0x8006F674. Exhausts all phase bytes with seven countdown values, plus varied globals, players, timers and helper results. Compares event, effect, renderer-table, global pointer, camera and audio state plus ordered helper calls. Stack-local scratch contents are excluded because the candidate and DOL use different frame layouts. It begins at 0x8006F09C; Process__10CKitchenSE's earlier water/geometry loop is outside scope.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_process_state_dispatch_path.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL composed Kitchen state-dispatch comparisons")

if __name__=="__main__":main()
