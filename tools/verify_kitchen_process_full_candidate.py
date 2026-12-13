"""Differentially verify the composed full Kitchen Process candidate."""
import hashlib,json,os,random,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_3,UC_PPC_REG_4,
    UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9,UC_PPC_REG_13,UC_PPC_REG_23,
    UC_PPC_REG_28,UC_PPC_REG_31,UC_PPC_REG_FPR1,UC_PPC_REG_FPR14,UC_PPC_REG_LR,UC_PPC_REG_CR,
    UC_PPC_REG_CTR,UC_PPC_REG_XER,UC_PPC_REG_FPSCR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME="Process__10CKitchenSE"
START=0x8006ED28
RESET,LOOKUP,RANDOM=0x8006E650,0x800B6CC8,0x80004B70
UNFREEZE,TIME,BOUNDED=0x8003BBE0,0x80029FF0,0x80004C18
ADD_CAMERA,REMOVE_CAMERA=0x8002B2E8,0x8002B37C
CREATE_EFFECT,STOP_EVENT,START_SOUND,STOP_MUSIC,START_MUSIC=0x8004DFCC,0x8007B9D4,0x8007B7F4,0x8007C274,0x8007C2F0
MESH_BEGIN,MESH_NEXT=0x800B1B00,0x800B1EC4
GLOBAL_PTR,FPS_GLOBAL=0x801A5B44,0x800FC960
EVENT,GAME,RENDERER,TABLE_ICE,TABLE_COND=0x816D0000,0x81800000,0x81880000,0x81890000,0x818A0000
EFFECT_SYSTEM,CAMERA,AUDIO=0x818B0000,0x818C0000,0x818D0000
ROWS,ROW_ITEMS=0x818E0000,0x81900000
PLAYER_COUNT_OFFSET,PLAYER_STRIDE,PLAYER_FLAG_OFFSET=0x2D874,0xB400,0xB8A8
SOURCE=ROOT/"research/kitchen_process_full_candidate.cpp"
LINKER=ROOT/"research/kitchen_process_full_candidate.ld"
SOURCES=["kitchen_event_paths.cpp","kitchen_water_mesh_path.cpp","kitchen_geometry_counter_path.cpp",
    "kitchen_geometry_effect_path.cpp","kitchen_process_state_dispatch_path.cpp",
    "kitchen_idle_geometry_dispatch_path.cpp","kitchen_idle_geometry_path.cpp","kitchen_thaw_players_path.cpp",
    "kitchen_idle_countdown_transition.cpp","kitchen_countdown_expiry_path.cpp","kitchen_freeze_dispatch_path.cpp",
    "kitchen_freeze_scale_path.cpp","kitchen_freeze_camera_transition_path.cpp","kitchen_freeze_rearm_path.cpp",
    "kitchen_freeze_delay_expiry_path.cpp"]
REPORT=ROOT/"build/research/kitchen-process-full-candidate-verification.json"

def build():
    zig,linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-full-candidate-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-full-candidate-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    sources=[SOURCE]+[ROOT/"research"/name for name in SOURCES]; objects=[]
    for source in sources:
        obj=ROOT/"build/research"/(source.stem+"_full_kitchen.o"); objects.append(obj)
        subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions",
            "-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic",
            "-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(source),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    elf=ROOT/"build/research/kitchen_process_full_candidate.elf"
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,*map(str,objects),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def float32_bits(value): return struct.unpack(">I",struct.pack(">f",value))[0]
def f32_to_fpr(bits):
    value=struct.unpack(">f",struct.pack(">I",bits))[0]
    return struct.unpack(">Q",struct.pack(">d",value))[0]

def player_flag(i): return GAME+i*PLAYER_STRIDE+PLAYER_FLAG_OFFSET

def initial_event(phase,combo,timer,rng):
    event=bytearray(rng.randbytes(0x200)); event[8]=phase; event[9]=timer
    struct.pack_into(">I",event,0xB8,combo&1); struct.pack_into(">I",event,0xB4,(combo>>1)&1)
    struct.pack_into(">I",event,0xBC,rng.choice((0,0,1,0x818D0100)))
    event[0xDC]=rng.choice((0,0xC7,4)); event[0x18]=rng.randrange(256)
    for j in range(3): struct.pack_into(">I",event,0x1C+j*4,0x81950000+j*0x1000)
    for off,value in ((0xA8,2.5),(0xAC,-3.25),(0xB0,10.0)): struct.pack_into(">f",event,off,value)
    return bytes(event)

def execute(dol,elf,candidate,seed,event,fixture):
    machine=PowerPCMachine(dol,{NAME:(START,"gpr")},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.mem_write(EVENT,event); c.mem_write(GAME,bytes(0x70000)); c.mem_write(RENDERER,bytes(0x3000))
    c.mem_write(TABLE_ICE,bytes(rng.randbytes(0x9c*256))); c.mem_write(TABLE_COND,bytes(rng.randbytes(0x9c*256)))
    c.mem_write(EFFECT_SYSTEM,bytes(rng.randbytes(0x300))); c.mem_write(CAMERA,bytes(0x200)); c.mem_write(AUDIO,bytes(0x200))
    c.mem_write(ROWS,bytes(0xA000)); c.mem_write(ROW_ITEMS,bytes(0x40000))
    c.mem_write(GLOBAL_PTR,struct.pack(">I",GAME)); c.mem_write(FPS_GLOBAL,struct.pack(">I",fixture["fps"]&0xffffffff))
    c.mem_write(GAME+0x2D87C,struct.pack(">I",RENDERER)); c.mem_write(GAME+0x2D878,struct.pack(">I",CAMERA))
    c.mem_write(GAME+0x2D888,struct.pack(">I",EFFECT_SYSTEM)); c.mem_write(GAME+0x2D894,struct.pack(">I",AUDIO))
    c.mem_write(GAME+0x2D89C,struct.pack(">I",fixture["gate"]&0xffffffff)); c.mem_write(GAME+PLAYER_COUNT_OFFSET,bytes([len(fixture["players"])]))
    c.mem_write(GAME+0x1E8,struct.pack(">I",ROWS)); c.mem_write(RENDERER+0x2068,struct.pack(">I",TABLE_ICE)); c.mem_write(RENDERER+0x20AC,struct.pack(">I",TABLE_COND))
    c.mem_write(EFFECT_SYSTEM+0x84,struct.pack(">I",fixture["effect_gate"]&0xffffffff))
    for i in range(256): c.mem_write(ROWS+i*0x9c,struct.pack(">I",ROW_ITEMS+0x20000+i*4))
    for i,(active,effect) in enumerate(fixture["players"]):
        c.mem_write(player_flag(i),struct.pack(">I",active&0xffffffff)); c.mem_write(GAME+i*PLAYER_STRIDE+0xE5C,struct.pack(">I",0x817C0000+i*0x100))
        c.mem_write(EFFECT_SYSTEM+0x88+i*4,struct.pack(">I",effect&0xffffffff))
    c.mem_write(STACK-0x48,bytes(fixture["scratch"]))
    calls=[]; lookup_n=[0]; random_n=[0]; time_n=[0]; begin_n=[0]; active_batches=[[]]; batch_step=[0]
    def hook(uc,address,size,user):
        if address==MESH_BEGIN:
            obj=uc.reg_read(UC_PPC_REG_3); mode=uc.reg_read(UC_PPC_REG_5)
            calls.append(("mesh_begin",obj,mode)); idx=min(begin_n[0],len(fixture["batches"])-1); begin_n[0]+=1
            active_batches[0]=fixture["batches"][idx]; batch_step[0]=0
            uc.mem_write(uc.reg_read(UC_PPC_REG_4),bytes(0x40))
        elif address==MESH_NEXT:
            cur=uc.reg_read(UC_PPC_REG_3); calls.append(("mesh_next",))
            if batch_step[0]>=len(active_batches[0]): uc.reg_write(UC_PPC_REG_3,0)
            else:
                entries=active_batches[0][batch_step[0]]; ptr=ROW_ITEMS+batch_step[0]*0x100+min(begin_n[0],4)*0x1000
                uc.mem_write(cur+0x34,struct.pack(">I",len(entries))); uc.mem_write(cur+0x38,struct.pack(">I",ptr))
                if entries: uc.mem_write(ptr,b"".join(struct.pack(">HH",a&0xffff,b&0xffff) for a,b in entries))
                batch_step[0]+=1; uc.reg_write(UC_PPC_REG_3,1)
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif address==RESET:
            calls.append(("reset",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
        elif address==LOOKUP:
            args=(uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)); calls.append(("lookup",*args))
            ids=fixture["ids"]; uc.reg_write(UC_PPC_REG_3,ids[lookup_n[0]%len(ids)]); lookup_n[0]+=1
        elif address==RANDOM:
            bits=fixture["offsets"][random_n[0]%len(fixture["offsets"])]; calls.append(("random",bits)); random_n[0]+=1
            uc.reg_write(UC_PPC_REG_FPR1,f32_to_fpr(bits))
        elif address==UNFREEZE:
            calls.append(("unfreeze",uc.reg_read(UC_PPC_REG_3)))
        elif address==TIME:
            value=fixture["times"][time_n[0]%len(fixture["times"])]; calls.append(("time",value)); time_n[0]+=1
            uc.reg_write(UC_PPC_REG_3,value&0xffffffff)
        elif address==BOUNDED:
            args=(uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)); calls.append(("bounded",*args)); uc.reg_write(UC_PPC_REG_3,fixture["delay"]&0xffffffff)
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
        else:
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR)); return
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    for address in (MESH_BEGIN,MESH_NEXT,RESET,LOOKUP,RANDOM,UNFREEZE,TIME,BOUNDED,ADD_CAMERA,REMOVE_CAMERA,CREATE_EFFECT,STOP_EVENT,START_SOUND,STOP_MUSIC,START_MUSIC):
        c.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
    if candidate:
        c.reg_write(UC_PPC_REG_3,EVENT)
        entry=machine.symbols[NAME]
    else:
        c.reg_write(UC_PPC_REG_3,EVENT)
        entry=START
    c.emu_start(entry,STOP,count=500000)
    nonvolatile_gpr=tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32))
    nonvolatile_fpr=tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18))
    abi=(c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_2),c.reg_read(UC_PPC_REG_13),c.reg_read(UC_PPC_REG_LR),c.reg_read(UC_PPC_REG_CR)&0x00fff000,nonvolatile_gpr,nonvolatile_fpr)
    return (bytes(c.mem_read(EVENT,0x200)),bytes(c.mem_read(EFFECT_SYSTEM,0x300)),
        bytes(c.mem_read(RENDERER,0x3000)),bytes(c.mem_read(TABLE_ICE,0x9c*256)),bytes(c.mem_read(TABLE_COND,0x9c*256)),
        bytes(c.mem_read(ROWS,0xA000)),bytes(c.mem_read(ROW_ITEMS,0x40000)),bytes(c.mem_read(CAMERA,0x200)),bytes(c.mem_read(AUDIO,0x200)),
        tuple(bytes(c.mem_read(player_flag(i),4)) for i in range(len(fixture["players"]))),calls,abi)

def make_fixture(rng,combo):
    batches=[]
    for _ in range(4):
        batches.append([[(rng.randrange(65536),rng.randrange(65536)) for _ in range(n)] for n in (0,1,3)])
    offsets=[float32_bits(v) for v in (-0.75,-0.25,0.0,0.125,0.5,0.875)]
    return {"fps":rng.choice((0,1,30,60,255,0xffffffff)),"gate":rng.choice((0,0,1)),"effect_gate":rng.choice((0,0,1,0xffffffff)),
        "players":[(rng.choice((0,0,1,0x100)),rng.choice((0,0,1))) for _ in range(rng.randrange(9))],"scratch":bytes(rng.randbytes(0x20)),
        "ids":[rng.randrange(256),rng.randrange(256)],"offsets":offsets,"times":[rng.choice((0,0x100,0xffffffff))],"delay":rng.getrandbits(32),
        "camera_id":rng.randrange(256),"batches":batches,"combo":combo}

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol,elf=Dol(ROOT/"baserom.dol"),build(); cases=[]; rng=random.Random(0xED28)
    timer_values=(0,1,2,0x33,0x34,0x51,0x77,0x78,0xff)
    for phase in range(256):
        for combo in range(4):
            state=bytearray(initial_event(phase,combo,timer_values[(phase+combo)%len(timer_values)],rng))
            cases.append((bytes(state),make_fixture(rng,combo)))
    for _ in range(256):
        phase=rng.choice((0,1,2,3,4,5,0x1A,0x31,0x32,0x33,0x34,0xFF)); combo=rng.randrange(4)
        state=initial_event(phase,combo,rng.randrange(256),rng)
        cases.append((state,make_fixture(rng,combo)))
    for i,(state,fixture) in enumerate(cases):
        seed=0xED280000+i
        ref=execute(dol,elf,False,seed,state,fixture); cand=execute(dol,elf,True,seed,state,fixture)
        if ref!=cand:
            raise AssertionError({"case":i,"phase":state[8],"countdown":state[9],"combo":fixture["combo"],
                "equal_parts":[ref[j]==cand[j] for j in range(len(ref))],"calls":(ref[10],cand[10]),
                "event_diffs":[k for k,(a,b) in enumerate(zip(ref[0],cand[0])) if a!=b][:20],
                "effect_diffs":[k for k,(a,b) in enumerate(zip(ref[1],cand[1])) if a!=b][:20],
                "abi_diffs":[j for j,(a,b) in enumerate(zip(ref[11],cand[11])) if a!=b],
                "gpr_diff_values":[(14+j,hex(a),hex(b)) for j,(a,b) in enumerate(zip(ref[11][5],cand[11][5])) if a!=b]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]+[ROOT/"research"/name for name in SOURCES]
    report={"status":"passed","name":NAME,"address":START,"size":2404,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
        "dependencies":["ProcessKitchenWaterAnimationPath","ProcessKitchenWaterMeshPath","ProcessKitchenGeometryEffectPath","ProcessKitchenStateDispatchPath",
            "ResetTextures__10CKitchenSEb","func_800B1B00","func_800B1EC4","PSR_ReturnGeometryFromID","RandomGeometryOffset__Fv",
            "UnFreezePlayer__11CPlayerAnim","TIME_GetElapsedGameTime__Fv","BoundedRandom__FUlUl",
            "AddControlPoint__7CCameraP5Vec3FT1b","RemoveControlPoint__7CCameraUc",
            "CreateEffect__4CsfxUiP5Vec3FfUcP10PSR_MATRIXUcPv","StopEvent__6CAudioPv","StartLevelSound__6CAudioi",
            "musunk_FUN_8007c274","musunk_FUN_8007c2f0 (intercepted identically; helper internals are outside the source claim)"],
        "scope":"Differentially verifies a one-argument callable reconstruction of the complete 2,404-byte Process__10CKitchenSE entry from 0x8006ED28 through its common epilogue at 0x8006F688. A small ABI adapter recreates the DOL 0x70-byte scratch frame and passes entry-SP-0x48 to the readable C++ body. Covers deadline initialization, effect reset, water animation, three-mesh traversal, geometry/counter/effect spawning, idle/random geometry, unfreeze scan and phase 0-4 handlers. Exhausts every phase byte with all four initialization-flag combinations and adds 256 boundary/random cases. Compares affected event/global/effect/renderer/cursor-row/player state, helper call arguments/order, ABI-preserved registers and final stack. Helper internals are intercepted identically and outside the source claim.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_process_full_candidate.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL full Kitchen Process comparisons")

if __name__=="__main__":main()
