"""Differentially verify state-5 stage-11 team/player setup."""
import hashlib,itertools,json,os,struct,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STOP,STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
NAME,ENTRY,JOIN="APP_ProcessState5Stage11Path__Fv",0x8000D8D4,0x8000F0E8
REPORT=ROOT/"build/research/app-process-state5-stage11-verification.json"
GAME_PTR,GAME,FE=0x801A5B44,0x80100000,0x80144000
SERVICES={"func_80008BA0":(0x80008BA0,1),"func_80009234":(0x80009234,1),"InformNewGameFrame__13CEventManager":(0x8000371C,1),"TIME_UpdateGameFrameCounter__Fv":(0x80029F08,0),"func_8003CE3C":(0x8003CE3C,2),"func_80029518":(0x80029518,1),"func_8003EB3C":(0x8003EB3C,8),"func_80047EA8":(0x80047EA8,5),"func_8003CF44":(0x8003CF44,1),"memset":(0x8003FF00,3)}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build():
 z,l=load_default_tools();out=ROOT/"build/research";out.mkdir(parents=True,exist_ok=True);src=ROOT/"research/app_process_candidates.cpp";obj=out/"app_process_candidates.o";elf=out/"app_process_state5_stage11.elf";lds=out/"app_process_state5_stage11.ld"
 lds.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n"+"\n".join(f"PROVIDE({n} = 0x{a:08X});" for n,(a,_) in SERVICES.items())+"\n",encoding="utf-8")
 env=os.environ.copy()
 for k,leaf in (("ZIG_GLOBAL_CACHE_DIR","app-state5-stage11-zig-global"),("ZIG_LOCAL_CACHE_DIR","app-state5-stage11-zig-local")):
  q=ROOT/"build"/leaf;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 cc=[str(z),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),"-c",str(src),"-o",str(obj)]
 link=[str(l),"-m","elf32ppc","-T",str(lds),"--unresolved-symbols=ignore-all",str(obj),"-o",str(elf)];subprocess.run(cc,cwd=ROOT,env=env,check=True);subprocess.run(link,cwd=ROOT,check=True)
 versions={"zig":subprocess.run([str(z),"version"],capture_output=True,text=True,check=True).stdout.strip(),"linker":subprocess.run([str(l),"--version"],capture_output=True,text=True,check=True).stdout.splitlines()[0]}
 return src,obj,elf,lds,cc,link,versions
def fixture(mask,teams,mode,shared,progress,flags):
 f={GAME_PTR:struct.pack(">I",GAME),0x800FC1F0:struct.pack(">I",0x80141000),0x800FC218:struct.pack(">I",0x80142000),GAME+0x500:struct.pack(">I",mask),GAME+0x4FC:struct.pack(">I",0x80145000),GAME+0x2D884:struct.pack(">I",0x80146000),GAME+0x518:struct.pack(">I",FE),0x80194BB8:bytes((5,5,0xA5,1,0x5A)),0x801A5C15:bytes((shared,)),FE+0x433:bytes((11,)),FE+0x434:bytes((0xB6,)),FE+0x5BC:bytes((len(teams),)),FE+0x5BE:bytes((mode,)),FE+0x5CC:bytes((flags[0],)),FE+0x5BF:bytes((flags[1],)),FE+0x56B:bytes((0,)),}
 for ti,chars in enumerate(teams):
  base=FE+0x560+ti*0x17;block=bytearray(0x17);block[3]=len(chars)
  for mi,char in enumerate(chars):
   block[mi]=0x20+ti*3+mi;block[4+mi]=char;block[8+mi]=0x40+ti*3+mi;block[11+mi]=0x60+ti*3+mi;block[14+mi]=0x80+ti*3+mi
  f[base]=bytes(block)
 return f
class Runner:
 def __init__(self,m,original):
  self.m,self.cpu,self.original,self.trace=m,m.cpu,original,[];self.progress_return=2;self.pcs=[]
  self.cpu.hook_add(UC_HOOK_CODE,lambda uc,pc,size,user:(self.pcs.append(pc),self.pcs.pop(0) if len(self.pcs)>100 else None))
  for name,(addr,n) in SERVICES.items():
   def hook(uc,pc,size,user,label=name,target=addr,count=n,r=self):
    if pc!=target:return
    args=tuple(uc.reg_read(UC_PPC_REG_3+i) for i in range(count))
    if label=="func_8003EB3C":
     sp=uc.reg_read(UC_PPC_REG_1);args+=tuple(struct.unpack(">I",uc.mem_read(sp+x,4))[0] for x in (8,12,16))
    if label=="func_80047EA8":
     ptrs=uc.reg_read(UC_PPC_REG_3+4);args=(args[:4],tuple(struct.unpack(">I",uc.mem_read(ptrs+4*i,4))[0] for i in range(3)))
    if label!="memset":r.trace.append((label,args))
    if label=="memset":
     dst,value,length=args
     if length:uc.mem_write(dst,bytes((value&255,))*min(length,0x10000))
     uc.reg_write(UC_PPC_REG_3,dst)
    if label=="func_80029518":uc.reg_write(UC_PPC_REG_3,r.progress_return)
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
  try:c.emu_start(ENTRY if self.original else self.m.symbols[NAME],STOP,count=3000000)
  except Exception:print("FAULT",hex(c.reg_read(UC_PPC_REG_PC)),"sp",hex(c.reg_read(UC_PPC_REG_1)),"trace",self.trace,"lr",hex(c.reg_read(UC_PPC_REG_LR)),"pcs",[hex(x) for x in self.pcs[-30:]]);raise
  target=JOIN if self.original else STOP
  if c.reg_read(UC_PPC_REG_PC)!=target:raise AssertionError(f"PC={c.reg_read(UC_PPC_REG_PC):#x}; expected {target:#x}")
  if c.reg_read(UC_PPC_REG_1)!=(STACK-0x108 if self.original else STACK):raise AssertionError("stack boundary mismatch")
  return list(self.trace)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8");src,obj,elf,lds,cc,link,versions=build();dp=ROOT/"baserom.dol";dol=Dol(dp);om=PowerPCMachine(dol,{NAME:(ENTRY,None)});cm=PowerPCMachine(dol,{NAME:(ENTRY,None)},elf=elf);o,c=Runner(om,True),Runner(cm,False);cases=[]
 scenarios=((((),),),) if False else ((),((),),((0,),),((0,1,2),),((0,),(1,)),((0,1),(1,2)),((1,),(2,),(1,)),((0,),(1,),(2,),(3,)),((2,1),(2,)))
 for teams,mode,shared,progress,flags,mask in itertools.product(scenarios,(0,1,255),(0,2),(0,0x55),( (0,0),(1,0),(0,2) ),(0,0x100)):
  if sum(map(len,teams))>4:continue
  init=fixture(mask,teams,mode,shared,progress,flags);o.progress_return=c.progress_return=progress;a=o.run(init);b=c.run(init)
  if a!=b:raise AssertionError(f"trace mismatch teams={teams}, mode={mode}, flags={flags}: {a!r} != {b!r}")
  ranges=((GAME,0x2D900),(FE,0x600),(0x80194BB8,5))
  if any(bytes(o.cpu.mem_read(addr,n))!=bytes(c.cpu.mem_read(addr,n)) for addr,n in ranges):raise AssertionError(f"memory mismatch teams={teams}, mode={mode}, flags={flags}")
  cases.append({"frame_mask":mask,"teams":[list(t) for t in teams],"mode":mode,"shared_color":shared,"progression_return":progress,"flags":list(flags),"trace":[[name,args] for name,args in a]})
 report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{"baserom.dol":sha(dp),"research/app_process_candidates.cpp":sha(src),"tools/verify_app_process_state5_stage11.py":sha(Path(__file__)),"build/research/app_process_state5_stage11.ld":sha(lds)},"elf_path":"build/research/app_process_state5_stage11.elf","elf_sha256":sha(elf),"object_path":"build/research/app_process_candidates.o","object_sha256":sha(obj),"per_function":{NAME:len(cases)},"per_function_addresses":{NAME:ENTRY},"cases":cases,"compile_command":cc,"link_command":link,"tool_versions":versions,"dependency_doubles":{name:{"address":f"0x{addr:08X}","behavior":"emulates memset" if name=="memset" else "records arguments and returns immediately"} for name,(addr,_) in SERVICES.items()},"scope":"APP_Process state-5 stage-11 team/player setup, duplicate-character matrix, progression/color selection, player initialization argument sequence, team link construction and common stage increment. Called helper internals are stubbed; this verifies the caller path and memory effects only."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
