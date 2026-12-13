"""Verify EXI device-ID dispatch and fallback state registration."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
NAME,ADDRESS="func_80090A60",0x80090A60
QUERY,FALLBACK=0x80090524,0x800908D4
GLOBALS=(0x80259A70,0x80259A74,0x80259A78,0x80259A7C)
KNOWN=[0x01020000,0x00000004,0x80000010,0x80000008,0x80000004,0xFFFFFFFF,0x80000020,0x00000020,0x00000010,0x00000008,0x01010000,0x02020000,0x03010000,0x04020100,0x04020300,0x04020200,0x04040404,0x04130000,0x04120000,0x04060000,0x04220000]
CASES=[(1,2,ident,1,1) for ident in KNOWN]+[(1,2,ident,1,1) for ident in (0,1,0x101,0x04040301,0xFFFFFFFF-1,0x80000000)]+[(0,0,0x12345678,0,1),(2,3,0x12345678,1,0),(3,1,0x70000,1,1)]
def build():
 zig,ld=load_default_tools();env=os.environ.copy()
 for key,folder in (("ZIG_GLOBAL_CACHE_DIR","90a60-global"),("ZIG_LOCAL_CACHE_DIR","90a60-local")):
  p=ROOT/"build"/folder;p.mkdir(parents=True,exist_ok=True);env[key]=str(p)
 src=ROOT/"research/func_80090A60_candidates.cpp";obj=ROOT/"build/research/func_80090A60.o";elf=ROOT/"build/research/func_80090A60.elf"
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 defs=[f"--defsym=func_80090524={QUERY:#x}",f"--defsym=func_800908D4={FALLBACK:#x}"]
 subprocess.run([str(ld),"-m","elf32ppc","-T",str(ROOT/"research/func_80090A60.ld"),"--gc-sections",f"-u{NAME}",*defs,str(obj),"-o",str(elf)],cwd=ROOT,check=True);return elf
def run(dol,elf,candidate,case):
 ch,dev,ident,query_ok,fallback_ok=case
 m=PowerPCMachine(dol,{NAME:(ADDRESS,None)},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu;calls=[]
 for a,v in zip(GLOBALS,(0xAAAAAAAA,0xBBBBBBBB,0xCCCCCCCC,0xDDDDDDDD)):c.mem_write(a,v.to_bytes(4,"big"))
 def hook(uc,pc,size,user):
  if pc==QUERY:
   a,b,p=(uc.reg_read(UC_PPC_REG_3+i) for i in range(3));calls.append(("query",a,b,"stack" if STACK-0x1000<=p<STACK else p));uc.mem_write(p,ident.to_bytes(4,"big"));uc.reg_write(UC_PPC_REG_3,query_ok);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
  elif pc==FALLBACK:
   a,b,p=(uc.reg_read(UC_PPC_REG_3+i) for i in range(3));calls.append(("fallback",a,b,"stack" if STACK-0x1000<=p<STACK else p));uc.reg_write(UC_PPC_REG_3,fallback_ok);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 c.hook_add(UC_HOOK_CODE,hook)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0);c.reg_write(UC_PPC_REG_3,ch);c.reg_write(UC_PPC_REG_4,dev)
 c.emu_start(m.symbols[NAME],STOP,count=100000)
 return calls,tuple(bytes(c.mem_read(a,4)) for a in GLOBALS),c.reg_read(UC_PPC_REG_1)
def main():
 elf,dol=build(),Dol(ROOT/"baserom.dol")
 for case in CASES:
  a=run(dol,elf,False,case);b=run(dol,elf,True,case)
  if a!=b:raise SystemExit(f"input={case}: original={a}; candidate={b}")
 tracked=["research/func_80090A60_candidates.cpp","research/func_80090A60.ld","tools/verify_func_80090A60.py","tools/ppc_harness.py","tools/dol.py"]
 report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},"comparison":"recognized device IDs bypassed fallback; unknown IDs used EXI probe and only successful fallback updated all four SDA globals; query failures left state unchanged","source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_80090A60.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_80090A60.elf").read_bytes()).hexdigest()}
 (ROOT/"build/research/func-80090A60-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")
if __name__=="__main__":main()
