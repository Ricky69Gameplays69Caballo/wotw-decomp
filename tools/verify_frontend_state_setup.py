"""Compare the frontend prompt setup routine with the pristine game DOL."""
import hashlib, json, os, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_8001FC18", 0x8001FC18
STATE, STATE_SIZE = 0x81600000, 0x7000
REPORT = ROOT / "build/research/frontend-state-setup-verification.json"

def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def build_candidate():
    zig, linker=load_default_tools(); out=ROOT/"build/research"; out.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","frontend-state-zig-global"),("ZIG_LOCAL_CACHE_DIR","frontend-state-zig-local")):
        cache=ROOT/"build"/name; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
    obj,elf=out/"frontend_state.o",out/"frontend_state.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-fno-pic","-ffunction-sections","-nostdlib","-c",str(ROOT/"research/frontend_state.cpp"),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/frontend_state.ld"),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def prepare(machine, mode, selected, player_states):
    machine.cpu.mem_write(STATE,bytes(STATE_SIZE))
    machine.cpu.mem_write(STATE+0xac,bytes((mode,)))
    for index,value in enumerate(player_states):
        machine.cpu.mem_write(STATE+0x2f28+index*0x90,bytes((value&0xff,)))
        selection=selected[index] if isinstance(selected,(tuple,list)) else selected
        machine.cpu.mem_write(STATE+0x3398+index*0x90,bytes((selection&0xff,)))

def main():
    elf=build_candidate(); dol=Dol(ROOT/"baserom.dol")
    functions={NAME:(ADDRESS,None)}
    original=PowerPCMachine(dol,functions)
    candidate=PowerPCMachine(dol,functions,elf=elf,use_original_symbols=True)
    scenarios=((0,0,(0,0,0,0)),(0,1,(1,1,1,1)),(1,2,(0,1,2,3)),
               (1,3,(3,2,1,0)),(0,0,(2,2,2,2)),(1,1,(0,2,0,2)),
               (0,2,(1,0,1,0)),(1,0,(3,3,2,2)),
               (2,(0,0,1,1),(3,4,5,6)),(2,(0,0,1,1),(4,3,6,5)),
               (2,(0,0,1,1),(3,3,5,6)),(2,(0,0,1,1),(3,4,5,7)))
    cases=[]
    for mode,selected,states in scenarios:
        snapshots=[]
        for machine in (original,candidate):
            prepare(machine,mode,selected,states)
            machine.call(NAME,STATE)
            snapshots.append(bytes(machine.cpu.mem_read(STATE,STATE_SIZE)))
        if snapshots[0]!=snapshots[1]:
            raise AssertionError({"mode":mode,"selected":selected,"states":states,"difference":next(i for i,(a,b) in enumerate(zip(*snapshots)) if a!=b)})
        ready=int.from_bytes(snapshots[0][0x6164:0x6168],"big")
        cases.append({"mode":mode,"selected":selected,"player_states":states,"ready_flag":ready})
    files=("baserom.dol","research/frontend_state.cpp","research/frontend_state.ld","tools/verify_frontend_state_setup.py","tools/ppc_harness.py","tools/dol.py")
    report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{p:sha256(ROOT/p) for p in files},"elf_path":"build/research/frontend_state.elf","elf_sha256":sha256(elf),"per_function":{"func_8001FC18":len(cases)},"per_function_addresses":{"func_8001FC18":ADDRESS},"cases":cases,"scope":"Original DOL and C candidate produced identical full 0x7000-byte frontend state for eight player-status selections spanning both prompt branches and mixed player states; original decision and configuration-copy helpers were used."}
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"status":"passed","function":NAME,"comparisons":len(cases),"report":str(REPORT)},indent=2))

if __name__=="__main__": main()
