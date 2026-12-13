"""Differentially verify state-5 stage-10 arena special-event initialization."""
import hashlib,itertools,json,os,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STOP,STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
NAME,ENTRY,JOIN="APP_ProcessState5Stage10Path__Fv",0x8000D8D4,0x8000F0E8
REPORT=ROOT/"build/research/app-process-state5-stage10-verification.json"
GAME_PTR,GAME,FE=0x801A5B44,0x80100000,0x80144000
EVENT,VTABLE,CALLBACK=0x80160000,0x80161000,0x80162000
LOAD=0x8000C440
SERVICES={"func_80008BA0":(0x80008BA0,1),"func_80009234":(0x80009234,1),"InformNewGameFrame__13CEventManager":(0x8000371C,1),"TIME_UpdateGameFrameCounter__Fv":(0x80029F08,0),"func_8000C440":(LOAD,2),"func_800701D0":(0x800701D0,1),"func_8006C2DC":(0x8006C2DC,1),"special_event_initialize_fixture":(CALLBACK,1)}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build():
 z,l=load_default_tools();out=ROOT/"build/research";out.mkdir(parents=True,exist_ok=True);src=ROOT/"research/app_process_candidates.cpp";obj=out/"app_process_candidates.o";elf=out/"app_process_state5_stage10.elf";ldscript=out/"app_process_state5_stage10.ld"
 ldscript.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n"+"\n".join(f"PROVIDE({n} = 0x{a:08X});" for n,(a,_) in SERVICES.items())+"\n",encoding="utf-8")
 env=os.environ.copy()
 for k,leaf in (("ZIG_GLOBAL_CACHE_DIR","app-state5-stage10-zig-global"),("ZIG_LOCAL_CACHE_DIR","app-state5-stage10-zig-local")):
  q=ROOT/"build"/leaf;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 cc=[str(z),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(src),"-o",str(obj)]
 link=[str(l),"-m","elf32ppc","-T",str(ldscript),"--unresolved-symbols=ignore-all",str(obj),"-o",str(elf)];subprocess.run(cc,cwd=ROOT,env=env,check=True);subprocess.run(link,cwd=ROOT,check=True)
 versions={"zig":subprocess.run([str(z),"version"],capture_output=True,text=True,check=True).stdout.strip(),"linker":subprocess.run([str(l),"--version"],capture_output=True,text=True,check=True).stdout.splitlines()[0]}
 return src,obj,elf,ldscript,cc,link,versions
def fixture(mask,arena,has_event,adjustment):
 f={GAME_PTR:struct.pack(">I",GAME),0x800FC1F0:struct.pack(">I",0x80141000),0x800FC218:struct.pack(">I",0x80142000),GAME+0x500:struct.pack(">I",mask),GAME+0x4FC:struct.pack(">I",0x80145000),GAME+0x2D884:struct.pack(">I",0x80146000),GAME+0x518:struct.pack(">I",FE),GAME+0x2D880:struct.pack(">I",0xDEADBEEF),0x80194BB8:bytes((5,5,0xA5,1,0x5A)),FE+0x433:bytes((10,)),FE+0x434:bytes((0xB6,)),FE+0x5BD:bytes((arena,)),EVENT:struct.pack(">I",VTABLE),VTABLE+0x10:struct.pack(">h",adjustment),VTABLE+0x14:struct.pack(">I",CALLBACK),CALLBACK:struct.pack(">I",0x4E800020)}
 return f
def cstring(uc,address,limit=256):
 out=bytearray()
 for n in range(limit):
  b=uc.mem_read(address+n,1)[0]
  if b==0:return bytes(out)
  out.append(b)
 raise AssertionError(f"unterminated resource path at {address:#x}")
class Runner:
 def __init__(self,m,original):
  self.m,self.cpu,self.original,self.trace=m,m.cpu,original,[]
  self.factory_return=0
  for name,(addr,n) in SERVICES.items():
   def hook(uc,pc,size,user,label=name,target=addr,count=n,r=self):
    if pc!=target:return
    args=tuple(uc.reg_read(UC_PPC_REG_3+i) for i in range(count))
    if label=="func_8000C440":r.trace.append((label,(args[0],cstring(uc,args[1]))))
    else:r.trace.append((label,args))
    if label=="func_800701D0":uc.reg_write(UC_PPC_REG_3,r.factory_return)
   self.cpu.hook_add(UC_HOOK_CODE,hook)
  if original:self.cpu.hook_add(UC_HOOK_CODE,self.stop_hook)
 def stop_hook(self,uc,pc,size,user):
  if pc==JOIN:uc.emu_stop()
 def run(self,initial):
  c=self.cpu;self.trace.clear()
  for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
  c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_0+2,0x802713A0);c.reg_write(UC_PPC_REG_0+13,0x802613A0)
  for a,v in initial.items():c.mem_write(a,v)
  for a,_ in SERVICES.values():c.mem_write(a,struct.pack(">I",0x4E800020))
  c.ctl_flush_tb()
  try:c.emu_start(ENTRY if self.original else self.m.symbols[NAME],STOP,count=2000000)
  except Exception:
   print("FAULT",hex(c.reg_read(UC_PPC_REG_PC)),"sp",hex(c.reg_read(UC_PPC_REG_1)),"r3-r5",[hex(c.reg_read(UC_PPC_REG_3+i)) for i in range(3)],"lr",hex(c.reg_read(UC_PPC_REG_LR)));raise
  target=JOIN if self.original else STOP
  if c.reg_read(UC_PPC_REG_PC)!=target:raise AssertionError(f"PC={c.reg_read(UC_PPC_REG_PC):#x}; expected {target:#x}")
  if c.reg_read(UC_PPC_REG_1)!=(STACK-0x108 if self.original else STACK):raise AssertionError("stack boundary mismatch")
  return list(self.trace)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8");src,obj,elf,lds,cc,link,versions=build();dp=ROOT/"baserom.dol";dol=Dol(dp);om=PowerPCMachine(dol,{NAME:(ENTRY,None)});cm=PowerPCMachine(dol,{NAME:(ENTRY,None)},elf=elf);o,c=Runner(om,True),Runner(cm,False);cases=[]
 scenarios=tuple((arena,has_event,(-8,0,4)[arena%3]) for arena in range(13) for has_event in (0,1))
 for mask,(arena,has_event,adjustment) in itertools.product((0,0x100),scenarios):
  event_return=EVENT if has_event else 0
  o.factory_return=c.factory_return=event_return
  init=fixture(mask,arena,has_event,adjustment);a=o.run(init);b=c.run(init)
  if a!=b:raise AssertionError(f"trace mismatch mask={mask:#x}, arena={arena}, event={has_event}, adjustment={adjustment}: {a!r} != {b!r}")
  og=bytes(o.cpu.mem_read(GAME,0x2D900));cg=bytes(c.cpu.mem_read(GAME,0x2D900));of=bytes(o.cpu.mem_read(FE,0x600));cf=bytes(c.cpu.mem_read(FE,0x600));ost=bytes(o.cpu.mem_read(0x80194BB8,5));cst=bytes(c.cpu.mem_read(0x80194BB8,5))
  if (og,of,ost)!=(cg,cf,cst):raise AssertionError(f"memory mismatch arena={arena}, event={has_event}")
  cases.append({"frame_mask":mask,"arena_index":arena,"factory_return":f"0x{event_return:08X}","virtual_adjustment":adjustment,"loader_trace":[[name,[f"0x{args[0]:08X}",args[1].decode("ascii")] if name=="func_8000C440" else list(args)] for name,args in a],"stage_after":of[0x433]})
 report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{"baserom.dol":sha(dp),"research/app_process_candidates.cpp":sha(src),"tools/verify_app_process_state5_stage10.py":sha(Path(__file__)),"build/research/app_process_state5_stage10.ld":sha(lds)},"elf_path":"build/research/app_process_state5_stage10.elf","elf_sha256":sha(elf),"object_path":"build/research/app_process_candidates.o","object_sha256":sha(obj),"per_function":{NAME:len(cases)},"per_function_addresses":{NAME:ENTRY},"cases":cases,"compile_command":cc,"link_command":link,"tool_versions":versions,"dependency_doubles":{"func_8000C440":{"address":f"0x{LOAD:08X}","behavior":"records resource pointer and formatted resource path, then returns"},"func_800701D0":{"address":"0x800701D0","behavior":"records arena byte and returns the configured event fixture pointer"},"func_8006C2DC":{"address":"0x8006C2DC","behavior":"records event pointer and returns"},"special_event_initialize_fixture":{"address":f"0x{CALLBACK:08X}","behavior":"records adjusted event this pointer and returns"}},"external_runtime":{"sprintf":{"address":"0x800825F8","behavior":"executed from original DOL by both original and candidate"}},"scope":"APP_Process state-5 stage-10 arena OSD path selection/formatting, resource loading, special-event factory return/store, arena-1 conditional setup helper and vtable adjustment/initialization through shared stage increment and common-tail join. Original DOL sprintf executes in both runs. Dependency calls are recorded with a configured event-object fixture; formatted path, callback arguments, game/frontend/state memory and stack boundary are compared. Factory/helper/callback internals are outside the claim."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"resource_load_calls":sum(1 for x in cases for call in x["loader_trace"] if call[0]=="func_8000C440"),"report":str(REPORT)},indent=2))
if __name__=="__main__":main()

