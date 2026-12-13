"""Differentially verify APP_Process state-5 frontend stages 12 and 13."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC

ENTRY, JOIN = 0x8000D8D4, 0x8000F0E8
NAMES={12:"APP_ProcessState5Stage12Path__Fv",13:"APP_ProcessState5Stage13Path__Fv"}
REPORT=ROOT/"build/research/app-process-state5-stages12-13-verification.json"
GAME_PTR,GAME,FRONTEND=0x801A5B44,0x80100000,0x80140000
SERVICES={
 "func_80008BA0":(0x80008BA0,1),"func_80009234":(0x80009234,1),
 "InformNewGameFrame__13CEventManager":(0x8000371C,1),"TIME_UpdateGameFrameCounter__Fv":(0x80029F08,0),
 "LoadAndInitMusic__6CAudiob":(0x8007AEE0,2),"APP_WidescreenMode__Fb":(0x8000C6A4,1),
 "PSR_SetBlackAsAlpha":(0x800B6AA4,1),"setFadeChange__5CFadeSc":(0x80009E2C,2),
 "Initialise__7CCamera":(0x8002A218,1),"StartLevelSound__6CAudioi":(0x8007B7F4,3),
 "musunk_FUN_8007c2f0":(0x8007C2F0,1),
}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build():
 zig,linker=load_default_tools(); out=ROOT/"build/research"; out.mkdir(parents=True,exist_ok=True)
 source=ROOT/"research/app_process_candidates.cpp"; obj=out/"app_process_candidates.o"; elf=out/"app_process_state5_stages12_13.elf"; script=out/"app_process_state5_stages12_13.ld"
 script.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n"+"\n".join(f"PROVIDE({n} = 0x{a:08X});" for n,(a,_) in SERVICES.items())+"\n",encoding="utf-8")
 env=os.environ.copy()
 for key,leaf in (("ZIG_GLOBAL_CACHE_DIR","app-process-state5-stages12-13-zig-global-cache"),("ZIG_LOCAL_CACHE_DIR","app-process-state5-stages12-13-zig-local-cache")):
  cache=ROOT/"build"/leaf; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
 cc=[str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(source),"-o",str(obj)]
 ld=[str(linker),"-m","elf32ppc","-T",str(script),"--unresolved-symbols=ignore-all",str(obj),"-o",str(elf)]
 subprocess.run(cc,cwd=ROOT,env=env,check=True); subprocess.run(ld,cwd=ROOT,check=True)
 versions={"zig":subprocess.run([str(zig),"version"],capture_output=True,text=True,check=True).stdout.strip(),"linker":subprocess.run([str(linker),"--version"],capture_output=True,text=True,check=True).stdout.splitlines()[0]}
 return source,obj,elf,script,cc,ld,versions
def fixture(stage,arena,wide,mask,n):
 rng=random.Random(0xE868+n)
 return {GAME_PTR:struct.pack(">I",GAME),0x800FC1F0:struct.pack(">I",0x80141000),0x800FC218:struct.pack(">I",0x80142000),GAME+0x500:struct.pack(">I",mask),GAME+0x2D884:struct.pack(">I",0x80143000),GAME+0x2D878:struct.pack(">I",0x80143100),GAME+0x2D890:struct.pack(">I",0x80143200),GAME+0x2D894:struct.pack(">I",0x80143300),GAME+0x518:struct.pack(">I",FRONTEND),0x80194BB8:bytes((5,5,0,0,0)),0x801A5BF4:struct.pack(">I",wide),FRONTEND+0x430:bytes(rng.getrandbits(8) for _ in range(0x140)),FRONTEND+0x433:bytes((stage,)),FRONTEND+0x5BD:bytes((arena,))}
def normalized_trace(trace):
 return [(name, args[1:] if name=="StartLevelSound__6CAudioi" else (() if name=="musunk_FUN_8007c2f0" else args)) for name,args in trace]
class Runner:
 def __init__(self,machine,original):
  self.machine,self.cpu,self.original,self.trace=machine,machine.cpu,original,[]
  for name,(addr,count) in SERVICES.items():
   def hook(uc,pc,size,user,label=name,target=addr,n=count,runner=self):
    if pc==target:
     args=tuple(uc.reg_read(UC_PPC_REG_3+i) for i in range(n)); runner.trace.append((label,args)); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
   self.cpu.hook_add(UC_HOOK_CODE,hook)
  if original: self.cpu.hook_add(UC_HOOK_CODE,self.stop_hook)
 def stop_hook(self,uc,pc,size,user):
  if pc==JOIN: uc.emu_stop()
 def run(self,name,initial):
  cpu=self.cpu; self.trace.clear()
  for i in range(32): cpu.reg_write(UC_PPC_REG_0+i,0)
  cpu.reg_write(UC_PPC_REG_1,STACK);cpu.reg_write(UC_PPC_REG_LR,STOP);cpu.reg_write(UC_PPC_REG_MSR,0x2000)
  for addr,data in initial.items():cpu.mem_write(addr,data)
  for addr,_ in SERVICES.values():cpu.mem_write(addr,struct.pack(">I",0x4E800020))
  cpu.ctl_flush_tb();start=ENTRY if self.original else self.machine.symbols[name]
  cpu.emu_start(start,STOP,count=120000)
  expected=JOIN if self.original else STOP
  if cpu.reg_read(UC_PPC_REG_PC)!=expected:raise AssertionError(f"stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}; expected {expected:#x}")
  if cpu.reg_read(UC_PPC_REG_1)!=(STACK-0x108 if self.original else STACK):raise AssertionError("stack boundary mismatch")
  return list(self.trace)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',encoding="utf-8")
 source,obj,elf,script,cc,ld,versions=build();dolpath=ROOT/"baserom.dol";dol=Dol(dolpath)
 om=PowerPCMachine(dol,{"original_path":(ENTRY,None)});cm=PowerPCMachine(dol,{name:(0,"gpr") for name in NAMES.values()},elf=elf)
 original,candidate=Runner(om,True),Runner(cm,False); cases=[]
 scenarios=[(12,0,0,0),(12,0,1,0x100)]
 scenarios.extend((13,arena,wide,mask) for arena in range(256) for wide,mask in ((0,0),(1,0x100)))
 for n,(stage,arena,wide,mask) in enumerate(scenarios):
  initial=fixture(stage,arena,wide,mask,n);name=NAMES[stage]
  expected=original.run(name,initial);actual=candidate.run(name,initial)
  if normalized_trace(expected)!=normalized_trace(actual):raise AssertionError(f"call trace mismatch stage={stage} arena={arena} wide={wide}: {normalized_trace(expected)!r} != {normalized_trace(actual)!r}")
  for address,size,label in ((GAME,0x2D900,"game"),(FRONTEND,0x600,"frontend"),(0x80194BB8,5,"application-state"),(0x801A5BF4,4,"widescreen")):
   if bytes(original.cpu.mem_read(address,size))!=bytes(candidate.cpu.mem_read(address,size)):raise AssertionError(f"{label} memory mismatch stage={stage} arena={arena} diffs={[(i,a,b) for i,(a,b) in enumerate(zip(bytes(original.cpu.mem_read(address,size)),bytes(candidate.cpu.mem_read(address,size)))) if a!=b][:20]}")
  expected_stage=stage+1
  expected_state=6 if stage==13 else 5
  if candidate.cpu.mem_read(0x80194BB8,1)[0]!=expected_state or candidate.cpu.mem_read(FRONTEND+0x433,1)[0]!=expected_stage:raise AssertionError(f"stage/state mismatch stage={stage}")
  cases.append({"stage":stage,"arena":arena,"widescreen":wide,"frame_mask":mask,"normalized_service_trace":normalized_trace(expected)})
 report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{"baserom.dol":sha(dolpath),"research/app_process_candidates.cpp":sha(source),"tools/verify_app_process_state5_stages12_13.py":sha(Path(__file__)),"build/research/app_process_state5_stages12_13.ld":sha(script)},"candidate_symbols":list(NAMES.values()),"address":f"0x{ENTRY:08X}","elf_path":"build/research/app_process_state5_stages12_13.elf","elf_sha256":sha(elf),"object_path":"build/research/app_process_candidates.o","object_sha256":sha(obj),"cases":len(cases),"compile_command":cc,"link_command":ld,"tool_versions":versions,"dependency_doubles":{n:{"address":f"0x{a:08X}","behavior":"records semantic arguments and returns"} for n,(a,_) in SERVICES.items()},"scope":"APP_Process state-5 frontend stage 12 audio initialization and stage 13 presentation/camera setup, arena-specific level sound dispatch, application state transition and shared stage advance through 0x8000F0E8. Stage 13 exhausts arena byte IDs 0-255 at two widescreen/frame-mask combinations; stage 12 tests both frame-mask conditions. Stack and affected game/frontend/application state are compared. Sound-buffer pointers are normalized because candidate and original stack-frame offsets differ; sound IDs, audio object, order, and all other service arguments are compared. Service bodies are hooked and outside this path claim."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
