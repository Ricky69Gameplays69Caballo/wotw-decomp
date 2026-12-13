"""Differentially verify APP_Process state-5 stage-0 match-load reset/event path."""
import hashlib, itertools, json, os, struct, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC

NAME, ORIGINAL_ENTRY, JOIN = "APP_ProcessState5Stage0Path__Fv", 0x8000D8D4, 0x8000F0E8
REPORT = ROOT / "build/research/app-process-state5-stage0-verification.json"
GAME_PTR, GAME, FRONTEND = 0x801A5B44, 0x80100000, 0x80140000
EVENT, VTABLE, CALLBACK = 0x80147000, 0x80148000, 0x80149000
SERVICES = {
 "func_80008BA0":(0x80008BA0,1), "func_80009234":(0x80009234,1),
 "InformNewGameFrame__13CEventManager":(0x8000371C,1), "TIME_UpdateGameFrameCounter__Fv":(0x80029F08,0),
 "func_80009190":(0x80009190,2), "ResetClockAndQueues__13CEventManager":(0x800034E0,1),
 "APP_ResetMemHeap__Fv":(0x8000F3DC,0), "func_80015800":(0x80015800,1),
}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build():
 zig, linker=load_default_tools(); out=ROOT/'build/research'; out.mkdir(parents=True,exist_ok=True)
 source=ROOT/'research/app_process_candidates.cpp'; obj=out/'app_process_candidates.o'; elf=out/'app_process_state5_stage0.elf'; script=out/'app_process_state5_stage0.ld'
 script.write_text('SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n'+'\n'.join(f'PROVIDE({n} = 0x{a:08X});' for n,(a,_) in SERVICES.items())+'\n',encoding='utf-8')
 env=os.environ.copy()
 for key,leaf in (("ZIG_GLOBAL_CACHE_DIR","app-process-state5-stage0-zig-global-cache"),("ZIG_LOCAL_CACHE_DIR","app-process-state5-stage0-zig-local-cache")):
  cache=ROOT/'build'/leaf; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
 cc=[str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/'include'),"-c",str(source),"-o",str(obj)]
 ld=[str(linker),"-m","elf32ppc","-T",str(script),"--unresolved-symbols=ignore-all",str(obj),"-o",str(elf)]
 subprocess.run(cc,cwd=ROOT,env=env,check=True); subprocess.run(ld,cwd=ROOT,check=True)
 versions={"zig":subprocess.run([str(zig),"version"],capture_output=True,text=True,check=True).stdout.strip(),"linker":subprocess.run([str(linker),"--version"],capture_output=True,text=True,check=True).stdout.splitlines()[0]}
 return source,obj,elf,script,cc,ld,versions
def fixture(frame_mask,event_present):
 f={GAME_PTR:struct.pack('>I',GAME),0x800FC1F0:struct.pack('>I',0x80141000),0x800FC218:struct.pack('>I',0x80142000),GAME+0x500:struct.pack('>I',frame_mask),GAME+0x2D884:struct.pack('>I',0x80143000),GAME+0x2D880:struct.pack('>I',EVENT if event_present else 0),GAME+0x518:struct.pack('>I',FRONTEND),0x80194BB8:bytes((5,5,0,1,0)),FRONTEND+0x433:bytes([0]),FRONTEND+0x434:bytes([0xB6])}
 if event_present: f.update({EVENT:struct.pack('>I',VTABLE),VTABLE+8:struct.pack('>h',4),VTABLE+0xC:struct.pack('>I',CALLBACK),CALLBACK:struct.pack('>I',0x4E800020)})
 return f
class Runner:
 def __init__(self,machine,original):
  self.machine,self.cpu,self.original,self.trace=machine,machine.cpu,original,[]
  for name,(addr,count) in SERVICES.items():
   def hook(uc,pc,size,user,label=name,target=addr,n=count,runner=self):
    if pc==target: runner.trace.append((label,tuple(uc.reg_read(UC_PPC_REG_3+i) for i in range(n))))
   self.cpu.hook_add(UC_HOOK_CODE,hook)
  def event_hook(uc,pc,size,user,runner=self):
   if pc==CALLBACK: runner.trace.append(("special-event-vcall",(uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_3+1))))
  self.cpu.hook_add(UC_HOOK_CODE,event_hook)
  if original: self.cpu.hook_add(UC_HOOK_CODE,self.stop_hook)
 def stop_hook(self,uc,pc,size,user):
  if pc==JOIN: uc.emu_stop()
 def run(self,initial):
  cpu=self.cpu; self.trace.clear()
  for i in range(32): cpu.reg_write(UC_PPC_REG_0+i,0)
  cpu.reg_write(UC_PPC_REG_1,STACK); cpu.reg_write(UC_PPC_REG_LR,STOP); cpu.reg_write(UC_PPC_REG_MSR,0x2000)
  for address,value in initial.items(): cpu.mem_write(address,value)
  for address,_ in SERVICES.values(): cpu.mem_write(address,struct.pack('>I',0x4E800020))
  cpu.ctl_flush_tb(); start=ORIGINAL_ENTRY if self.original else self.machine.symbols[NAME]
  cpu.emu_start(start,STOP,count=100000)
  target=JOIN if self.original else STOP
  if cpu.reg_read(UC_PPC_REG_PC)!=target: raise AssertionError(f"stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}; expected {target:#x}")
  expected_sp=STACK-0x108 if self.original else STACK
  if cpu.reg_read(UC_PPC_REG_1)!=expected_sp: raise AssertionError("stack boundary mismatch")
  return list(self.trace)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',encoding='utf-8')
 source,obj,elf,script,cc,ld,versions=build(); dol_path=ROOT/'baserom.dol'; dol=Dol(dol_path)
 om=PowerPCMachine(dol,{NAME:(ORIGINAL_ENTRY,None)}); cm=PowerPCMachine(dol,{NAME:(ORIGINAL_ENTRY,None)},elf=elf); orig,cand=Runner(om,True),Runner(cm,False)
 cases=[]
 for mask,event_present in itertools.product((0,0x100),(False,True)):
  initial=fixture(mask,event_present); expected=orig.run(initial); actual=cand.run(initial)
  if expected!=actual: raise AssertionError(f"trace mismatch mask={mask:#x}, event={event_present}: {expected!r} != {actual!r}")
  og=bytes(orig.cpu.mem_read(GAME,0x2D900)); cg=bytes(cand.cpu.mem_read(GAME,0x2D900)); os_=bytes(orig.cpu.mem_read(0x80194BB8,5)); cs=bytes(cand.cpu.mem_read(0x80194BB8,5))
  if og!=cg or os_!=cs: raise AssertionError(f"memory mismatch mask={mask:#x}, event={event_present}")
  if struct.unpack('>I',og[0x2D880:0x2D884])[0]!=0: raise AssertionError('special-event pointer was not cleared')
  cases.append({"frame_mask":mask,"special_event_present":event_present,"trace":[[n,[f"0x{x:08X}" for x in args]] for n,args in expected],"mode_fields":[f"0x{x:08X}" for x in struct.unpack('>II',og[0x2D8AC:0x2D8B4])]})
 report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{"baserom.dol":sha(dol_path),"research/app_process_candidates.cpp":sha(source),"tools/verify_app_process_state5_stage0.py":sha(Path(__file__)),"build/research/app_process_state5_stage0.ld":sha(script)},"elf_path":"build/research/app_process_state5_stage0.elf","elf_sha256":sha(elf),"object_path":"build/research/app_process_candidates.o","object_sha256":sha(obj),"per_function":{NAME:len(cases)},"per_function_addresses":{NAME:ORIGINAL_ENTRY},"cases":cases,"compile_command":cc,"link_command":ld,"tool_versions":versions,"dependency_doubles":{n:{"address":f"0x{a:08X}","behavior":"records arguments and returns"} for n,(a,_) in SERVICES.items()},"dynamic_virtual_callback":{"address":f"0x{CALLBACK:08X}","behavior":"records adjusted this and integer argument, returns"},"scope":"APP_Process state-5 frontend stage-0 heap/event reset, optional adjusted special-event vcall, frontend initializer and shared stage increment through 0x8000F0E8. Compares dependency order/arguments, cleared event pointer, frontend stage bytes, state bytes and stack boundary. Dependencies are return-only hooks and outside this path claim."}
 REPORT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8'); print(json.dumps({"status":"passed","cases":len(cases),"report":str(REPORT),"elf_sha256":report['elf_sha256']},indent=2))
if __name__=='__main__': main()
