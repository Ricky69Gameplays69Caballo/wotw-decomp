"""Verify EXI transfer wrapper sequencing and returned signature checks."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
NAME,ADDRESS="func_800908D4",0x800908D4
ADDR={"func_8008F98C":0x8008F98C,"func_80090314":0x80090314,"EXISelect":0x8008FB54,"func_8008EFEC":0x8008EFEC,"func_8008F3D4":0x8008F3D4,"EXIDeselect":0x8008FC80,"EXIUnlock":0x80090408,"func_8008FA98":0x8008FA98}
OUT=0x801E0000
CASES=[
 (0,0,0,1,1,[1,1],[1,1],1,0x12345678),
 (0,0,1,1,1,[1,1],[1,1],1,0x12345678),
 (0,0,1,0,1,[1,1],[1,1],1,0x12345678),
 (0,1,0,1,1,[1,1],[1,1],1,0x12345678),
 (0,1,1,1,0,[1,1],[1,1],1,0x12345678),
 (0,1,1,1,1,[0,1],[1,1],1,0x12345678),
 (0,1,1,1,1,[1,0],[1,1],1,0x12345678),
 (0,1,1,1,1,[1,1],[0,1],1,0x12345678),
 (0,1,1,1,1,[1,1],[1,0],1,0x12345678),
 (0,1,1,1,1,[1,1],[1,1],0,0x12345678),
 (0,1,1,1,1,[1,1],[1,1],1,0xFFFFFFFF),
 (2,0,1,1,1,[1,1],[1,1],1,0x12345678),
 (1,1,1,1,1,[1,1],[1,1],1,0x12345678),
]
def build():
 zig,ld=load_default_tools();env=os.environ.copy()
 for key,folder in (("ZIG_GLOBAL_CACHE_DIR","908d4-global"),("ZIG_LOCAL_CACHE_DIR","908d4-local")):
  p=ROOT/"build"/folder;p.mkdir(parents=True,exist_ok=True);env[key]=str(p)
 src=ROOT/"research/func_800908D4_candidates.cpp";obj=ROOT/"build/research/func_800908D4.o";elf=ROOT/"build/research/func_800908D4.elf"
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 defs=[f"--defsym={n}={a:#x}" for n,a in ADDR.items()]
 subprocess.run([str(ld),"-m","elf32ppc","-T",str(ROOT/"research/func_800908D4.ld"),"--gc-sections",f"-u{NAME}",*defs,str(obj),"-o",str(elf)],cwd=ROOT,check=True);return elf
def run(dol,elf,candidate,case):
 ch,dev,lock,ready,selected,transfers,checks,deselect,word=case
 m=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
 c.mem_write(OUT,word.to_bytes(4,"big"));calls=[];ti=ci=0
 def hook(uc,pc,size,user):
  nonlocal ti,ci
  if pc in ADDR.values():
   name=next(n for n,a in ADDR.items() if a==pc)
   if name=="func_8008F98C":
    a,b=uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4);calls.append(("lock-check",a,b,lock));uc.reg_write(UC_PPC_REG_3,lock)
   elif name=="func_80090314":
    a,b,p=(uc.reg_read(UC_PPC_REG_3+i) for i in range(3));calls.append(("ready",a,b,p));uc.reg_write(UC_PPC_REG_3,ready)
   elif name=="EXISelect":
    calls.append(("select",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),uc.reg_read(UC_PPC_REG_5)));uc.reg_write(UC_PPC_REG_3,selected)
   elif name=="func_8008EFEC":
    a,p,n,x,y=(uc.reg_read(UC_PPC_REG_3+i) for i in range(5));v=transfers[min(ti,len(transfers)-1)];ti+=1;calls.append(("transfer",a,"stack" if STACK-0x1000<=p<STACK else p,n,x,y,v))
    if p and v and n==4 and x==0:uc.mem_write(p,word.to_bytes(4,"big"))
    uc.reg_write(UC_PPC_REG_3,v)
   elif name=="func_8008F3D4":
    v=checks[min(ci,len(checks)-1)];ci+=1;calls.append(("check",uc.reg_read(UC_PPC_REG_3),v));uc.reg_write(UC_PPC_REG_3,v)
   elif name=="EXIDeselect":
    calls.append(("deselect",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_3,deselect)
   elif name=="EXIUnlock":
    calls.append(("unlock",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_3,1)
   elif name=="func_8008FA98":
    calls.append(("release",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_3,1)
   uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 def setup():
  for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
  c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
  c.reg_write(UC_PPC_REG_3,ch);c.reg_write(UC_PPC_REG_4,dev);c.reg_write(UC_PPC_REG_5,OUT)
 c.hook_add(UC_HOOK_CODE,hook);setup();c.emu_start(m.symbols[NAME],STOP,count=100000)
 return c.reg_read(UC_PPC_REG_3),calls,bytes(c.mem_read(OUT,4)),c.reg_read(UC_PPC_REG_1)
def main():
 elf,dol=build(),Dol(ROOT/"baserom.dol")
 for case in CASES:
  a=run(dol,elf,False,case);b=run(dol,elf,True,case)
  if a!=b:raise SystemExit(f"input={case}: original={a}; candidate={b}")
 tracked=["research/func_800908D4_candidates.cpp","research/func_800908D4.ld","tools/verify_func_800908D4.py","tools/ppc_harness.py","tools/dol.py"]
 report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},"comparison":"return value, lock/readiness/select/transfer/check/deselect/unlock call trace, output data, and stack matched across 13 success and failure cases with deterministic EXI helper doubles","source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_800908D4.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_800908D4.elf").read_bytes()).hexdigest()}
 (ROOT/"build/research/func-800908D4-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")
if __name__=="__main__":main()
