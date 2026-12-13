"""Differentially verify game tick advancement and timeout event conditions."""
import hashlib, json, os, struct, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "TIME_UpdateGameFrameCounter__Fv", 0x80029F08
POST_EVENT = 0x80003604
GAME, STATE, EVENT_MANAGER, RECORDER = 0x81600000, 0x81640000, 0x817E0000, 0x81800000
GAME_POINTER, SETTING, TICKS, FPS = 0x801A5B44, 0x801A5C10, 0x801740E0, 0x800FC960
REPORT = ROOT / "build/research/time-frame-counter-verification.json"

def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def build_candidate():
    zig,linker=load_default_tools(); out=ROOT/"build/research"; out.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","time-frame-zig-global"),("ZIG_LOCAL_CACHE_DIR","time-frame-zig-local")):
        cache=ROOT/"build"/name; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
    obj,elf=out/"time_frame_counter.o",out/"time_frame_counter.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-fno-pic","-ffunction-sections","-nostdlib","-c",str(ROOT/"research/time_frame_counter.cpp"),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/time_frame_counter.ld"),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def install_post_event_stub(machine):
    words=(0x3CE08180,0x60E70000,0x90670000,0x90870004,
           0x90A70008,0x90C7000C,0x4E800020)
    machine.cpu.mem_write(POST_EVENT,struct.pack(">7I",*words))

def prepare(machine, gate_a, gate_b, pause, setting, state, initial_ticks, fps):
    machine.cpu.mem_write(GAME,bytes(0x2D900)); machine.cpu.mem_write(STATE,bytes(0x600))
    machine.cpu.mem_write(GAME_POINTER,GAME.to_bytes(4,"big"))
    machine.cpu.mem_write(SETTING,(setting&0xffffffff).to_bytes(4,"big"))
    machine.cpu.mem_write(TICKS,(initial_ticks&0xffffffff).to_bytes(4,"big"))
    machine.cpu.mem_write(FPS,(fps&0xffffffff).to_bytes(4,"big"))
    machine.cpu.mem_write(GAME+0x2D8AC,gate_a.to_bytes(4,"big"))
    machine.cpu.mem_write(GAME+0x2D8B0,gate_b.to_bytes(4,"big"))
    machine.cpu.mem_write(GAME+0x2B0,pause.to_bytes(4,"big"))
    machine.cpu.mem_write(GAME+0x518,STATE.to_bytes(4,"big"))
    machine.cpu.mem_write(STATE+0x5BE,bytes((state,)))
    machine.cpu.mem_write(GAME+0x2D884,EVENT_MANAGER.to_bytes(4,"big"))
    machine.cpu.mem_write(RECORDER,bytes(16)); install_post_event_stub(machine)

def main():
    elf=build_candidate(); dol=Dol(ROOT/"baserom.dol")
    functions={NAME:(ADDRESS,None)}
    original=PowerPCMachine(dol,functions); candidate=PowerPCMachine(dol,functions,elf=elf,use_original_symbols=True)
    scenarios=(
        (0,0,0,5,5,0,30),(1,0,0,5,5,0,30),(1,1,0,5,5,0,30),(0,1,0,5,5,0,30),
        (0,0,0,5,5,149,30),(0,0,0,5,5,150,30),(0,0,0,5,5,151,30),
        (0,0,0,4,0,59,30),(0,0,0,4,0,60,30),(0,0,0,4,0,61,30),
        (0,0,1,4,0,59,30),(0,0,0,-1,0,100,30),(0,0,0,-1,5,899,30),
        (0,0,0,-1,5,900,30),(0,0,0,-1,5,901,30),(0,0,0,2,5,59,30),
        (0,0,0,-2,0,0xffffffc1,30),(0,0,0,2,0,0xffffffff,30),
    )
    cases=[]
    for gate_a,gate_b,pause,setting,state,initial_ticks,fps in scenarios:
        observations=[]
        for machine in (original,candidate):
            prepare(machine,gate_a,gate_b,pause,setting,state,initial_ticks,fps)
            machine.call(NAME)
            ticks=int.from_bytes(machine.cpu.mem_read(TICKS,4),"big")
            event=tuple(int.from_bytes(machine.cpu.mem_read(RECORDER+i*4,4),"big") for i in range(4))
            observations.append((ticks,event))
        if observations[0]!=observations[1]: raise AssertionError({"scenario":(gate_a,gate_b,pause,setting,state,initial_ticks,fps),"observed":observations})
        expected_ticks=initial_ticks if gate_a and not gate_b else (initial_ticks+1)&0xffffffff
        expected_event=(0,0,0,0)
        if expected_ticks!=(initial_ticks&0xffffffff) and not pause and (setting!=-1 or state==5):
            seconds=30 if state==5 else setting
            target=((seconds&0xffffffff)*fps)&0xffffffff
            if expected_ticks==target:
                expected_event=(EVENT_MANAGER,0x106,0,0)
        if observations[0]!=(expected_ticks,expected_event):
            raise AssertionError({"scenario":(gate_a,gate_b,pause,setting,state,initial_ticks,fps),"observed":observations[0],"expected":(expected_ticks,expected_event)})
        cases.append({"gate_a":gate_a,"gate_b":gate_b,"pause":pause,"setting":setting,"state":state,"initial_ticks":initial_ticks,"fps":fps,"ticks_after":observations[0][0],"posted_event":observations[0][1][1]})
    files=("baserom.dol","research/time_frame_counter.cpp","research/time_frame_counter.ld","tools/verify_time_frame_counter.py","tools/ppc_harness.py","tools/dol.py")
    report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{p:sha256(ROOT/p) for p in files},"elf_path":"build/research/time_frame_counter.elf","elf_sha256":sha256(elf),"per_function":{"TIME_UpdateGameFrameCounter__Fv":len(cases)},"per_function_addresses":{"TIME_UpdateGameFrameCounter__Fv":ADDRESS},"cases":cases,"scope":"Original and C routine matched 18 scenarios for early-return gates, tick increments, pause suppression, sentinel timing, exact timeout frames, signed/wrapping values, and event arguments. PostEvent is replaced by the same argument recorder stub in both machines."}
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"status":"passed","function":NAME,"comparisons":len(cases),"report":str(REPORT)},indent=2))

if __name__=="__main__": main()
