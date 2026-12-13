"""Differentially verify APP_Process state-5 frontend stage-4 resource-dispatch path."""
import hashlib,itertools,json,os,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STOP,STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
NAME,ENTRY,JOIN="APP_ProcessState5Stage4Path__Fv",0x8000D8D4,0x8000F0E8
REPORT=ROOT/"build/research/app-process-state5-stage4-verification.json"
GAME_PTR,GAME,FE=0x801A5B44,0x80100000,0x80140000
SERVICES={"func_80008BA0":(0x80008BA0,1),"func_80009234":(0x80009234,1),"InformNewGameFrame__13CEventManager":(0x8000371C,1),"TIME_UpdateGameFrameCounter__Fv":(0x80029F08,0),"func_8002F694":(0x8002F694,2)}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build():
 z,l=load_default_tools();out=ROOT/"build/research";out.mkdir(parents=True,exist_ok=True);src=ROOT/"research/app_process_candidates.cpp";obj=out/"app_process_candidates.o";elf=out/"app_process_state5_stage4.elf";ldscript=out/"app_process_state5_stage4.ld"
 ldscript.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n"+"\n".join(f"PROVIDE({n} = 0x{a:08X});" for n,(a,_) in SERVICES.items())+"\n",encoding="utf-8")
 env=os.environ.copy()
 for k,leaf in (("ZIG_GLOBAL_CACHE_DIR","app-state5-stage4-zig-global"),("ZIG_LOCAL_CACHE_DIR","app-state5-stage4-zig-local")):
  q=ROOT/"build"/leaf;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 cc=[str(z),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(src),"-o",str(obj)]
 link=[str(l),"-m","elf32ppc","-T",str(ldscript),"--unresolved-symbols=ignore-all",str(obj),"-o",str(elf)];subprocess.run(cc,cwd=ROOT,env=env,check=True);subprocess.run(link,cwd=ROOT,check=True)
 versions={"zig":subprocess.run([str(z),"version"],capture_output=True,text=True,check=True).stdout.strip(),"linker":subprocess.run([str(l),"--version"],capture_output=True,text=True,check=True).stdout.splitlines()[0]}
 return src,obj,elf,ldscript,cc,link,versions
def fixture(mask,selection,mode):return {GAME_PTR:struct.pack(">I",GAME),0x800FC1F0:struct.pack(">I",0x80141000),0x800FC218:struct.pack(">I",0x80142000),GAME+0x500:struct.pack(">I",mask),GAME+0x514:struct.pack(">I",0x80143000),GAME+0x518:struct.pack(">I",FE),0x80194BB8:bytes((5,5,0,0,selection)),0x800FCC8D:bytes((mode,)),GAME+0x2D87C:struct.pack(">I",0x80143000),FE+0x433:bytes((4,)),FE+0x434:bytes((6,)),FE+0x5BD:bytes((selection,))}
class Runner:
 def __init__(self,m,original):
  self.m,self.cpu,self.original,self.trace=m,m.cpu,original,[]
  for name,(addr,n) in SERVICES.items():
   def hook(uc,pc,size,user,label=name,target=addr,count=n,r=self):
    if pc==target:r.trace.append((label,tuple(uc.reg_read(UC_PPC_REG_3+i) for i in range(count))))
   self.cpu.hook_add(UC_HOOK_CODE,hook)
  if original:self.cpu.hook_add(UC_HOOK_CODE,self.stop_hook)
 def stop_hook(self,uc,pc,size,user):
  if pc==JOIN:uc.emu_stop()
 def run(self,initial):
  c=self.cpu;self.trace.clear()
  for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
  c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
  for a,v in initial.items():c.mem_write(a,v)
  for a,_ in SERVICES.values():c.mem_write(a,struct.pack(">I",0x4E800020))
  c.ctl_flush_tb();c.emu_start(ENTRY if self.original else self.m.symbols[NAME],STOP,count=100000);target=JOIN if self.original else STOP
  if c.reg_read(UC_PPC_REG_PC)!=target:raise AssertionError(f"PC={c.reg_read(UC_PPC_REG_PC):#x}, expected {target:#x}")
  if c.reg_read(UC_PPC_REG_1)!=(STACK-0x108 if self.original else STACK):raise AssertionError("stack mismatch")
  return list(self.trace)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8");src,obj,elf,lds,cc,link,versions=build();dp=ROOT/"baserom.dol";dol=Dol(dp);om=PowerPCMachine(dol,{NAME:(ENTRY,None)});cm=PowerPCMachine(dol,{NAME:(ENTRY,None)},elf=elf);o,c=Runner(om,True),Runner(cm,False);cases=[]
 for mask,sel,mode in itertools.product((0,0x100),(0,1,255),(0,7,255)):
  init=fixture(mask,sel,mode);a=o.run(init);b=c.run(init)
  if a!=b:raise AssertionError(f"trace mismatch {mask:#x}/{sel}/{mode}: {a!r} != {b!r}")
  og=bytes(o.cpu.mem_read(GAME,0x2D900));cg=bytes(c.cpu.mem_read(GAME,0x2D900));of=bytes(o.cpu.mem_read(FE,0x500));cf=bytes(c.cpu.mem_read(FE,0x500));ost=bytes(o.cpu.mem_read(0x80194BB8,5));cst=bytes(c.cpu.mem_read(0x80194BB8,5))
  if (og,of,ost)!=(cg,cf,cst):raise AssertionError("memory mismatch")
  cases.append({"frame_mask":mask,"selection_byte":sel,"mode_byte":mode,"trace":[[n,[f"0x{x:08X}" for x in args]] for n,args in a],"stage_after":of[0x433]})
 report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{"baserom.dol":sha(dp),"research/app_process_candidates.cpp":sha(src),"tools/verify_app_process_state5_stage4.py":sha(Path(__file__)),"build/research/app_process_state5_stage4.ld":sha(lds)},"elf_path":"build/research/app_process_state5_stage4.elf","elf_sha256":sha(elf),"object_path":"build/research/app_process_candidates.o","object_sha256":sha(obj),"per_function":{NAME:len(cases)},"per_function_addresses":{NAME:ENTRY},"cases":cases,"compile_command":cc,"link_command":link,"tool_versions":versions,"dependency_doubles":{n:{"address":f"0x{a:08X}","behavior":"records arguments and returns"} for n,(a,_) in SERVICES.items()},"scope":"APP_Process state-5 frontend stage-4 helper arguments (game resource pointer at +0x2D87C and frontend byte 0x5BD) and stage advance through the common-tail join. DOL call arguments, game/frontend globals, application-state bytes and stack boundary are compared. The called helper is a return-only stub; its internal effects remain outside this path claim."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"report":str(REPORT)},indent=2))
if __name__=="__main__":main()


