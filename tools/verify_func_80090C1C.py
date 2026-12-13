"""Verify EXI signature and console-type state handling against the DOL."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
NAME,ADDRESS="func_80090C1C",0x80090C1C
CONSOLE=0x80000000
ORIGINAL_CONSOLE=0x800885FC
CASES=[(magic,typ) for magic in (0,0xA5FF005A,0x12345678,0xFFFFFFFF) for typ in (0,0x10000000,0x80000000,0x10000001)]
def build():
 zig,ld=load_default_tools();env=os.environ.copy()
 for key,folder in (("ZIG_GLOBAL_CACHE_DIR","90c1c-global"),("ZIG_LOCAL_CACHE_DIR","90c1c-local")):
  p=ROOT/"build"/folder;p.mkdir(parents=True,exist_ok=True);env[key]=str(p)
 src=ROOT/"research/func_80090C1C_candidates.cpp";obj=ROOT/"build/research/func_80090C1C.o";elf=ROOT/"build/research/func_80090C1C.elf"
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 subprocess.run([str(ld),"-m","elf32ppc","-T",str(ROOT/"research/func_80090C1C.ld"),"--gc-sections",f"-u{NAME}",f"--defsym=OSGetConsoleType={CONSOLE:#x}",str(obj),"-o",str(elf)],cwd=ROOT,check=True);return elf
def run(dol,elf,candidate,case):
 magic,typ=case;m=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
 for a,v in zip((0x80259A70,0x80259A74,0x80259A78,0x80259A7C),(0x11111111,0x22222222,0x33333333,magic)):c.mem_write(a,v.to_bytes(4,"big"))
 calls=[]
 def hook(uc,pc,size,user):
  if pc in (CONSOLE,ORIGINAL_CONSOLE):
   calls.append(("console-type",));uc.reg_write(UC_PPC_REG_3,typ);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 c.hook_add(UC_HOOK_CODE,hook)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
 # PowerPCMachine.call() reinitializes the GPRs, including r13. This routine
 # reads its EXI signature through the small-data base, so start it directly
 # after setting the ABI state above.
 c.emu_start(ADDRESS,STOP,count=100000)
 result=c.reg_read(UC_PPC_REG_3)
 return result,calls,tuple(bytes(c.mem_read(a,4)) for a in (0x80259A70,0x80259A74,0x80259A78,0x80259A7C)),c.reg_read(UC_PPC_REG_1)
def main():
 elf,dol=build(),Dol(ROOT/"baserom.dol")
 for case in CASES:
  a=run(dol,elf,False,case);b=run(dol,elf,True,case)
  if a!=b:raise SystemExit(f"input={case}: original={a}; candidate={b}")
 tracked=["research/func_80090C1C_candidates.cpp","research/func_80090C1C.ld","tools/verify_func_80090C1C.py","tools/ppc_harness.py","tools/dol.py"]
 report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},"comparison":"magic signature early return, console type bit branch, global channel/device reset and signature writes matched across 16 states","source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_80090C1C.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_80090C1C.elf").read_bytes()).hexdigest()}
 (ROOT/"build/research/func-80090C1C-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")
if __name__=="__main__":main()
