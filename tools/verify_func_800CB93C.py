"""Differentially verify the interrupt-protected global setter."""
import hashlib,json,os,random,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK,STOP
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC

NAME="func_800CB93C";ADDRESS=0x800CB93C;SDA_BASE=0x802613A0;GLOBAL=0x80259E30
REPORT=ROOT/"build/research/func-800cb93c-verification.json";SOURCE=ROOT/"research/func_800CB93C_candidates.cpp";LINKER_SCRIPT=ROOT/"research/func_800CB93C_candidate.ld"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(m,value):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,SDA_BASE);c.reg_write(UC_PPC_REG_3,value)
 c.emu_start(m.symbols[NAME],STOP,count=1000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise RuntimeError("routine failed to return")
 if c.reg_read(UC_PPC_REG_1)!=STACK or c.reg_read(UC_PPC_REG_13)!=SDA_BASE:raise AssertionError("stack or SDA not preserved")
 if any(c.reg_read(UC_PPC_REG_0+i)!=0 for i in range(14,32)):raise AssertionError("callee-saved GPR changed")
 return c.reg_read(UC_PPC_REG_3),c.reg_read(UC_PPC_REG_MSR)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
 zig,linker=load_default_tools();obj=ROOT/"build/research/func_800CB93C_candidates.o";elf=ROOT/"build/research/func_800CB93C_candidates.elf";env=os.environ.copy()
 for k,n in (("ZIG_GLOBAL_CACHE_DIR","func-800cb93c-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800cb93c-zig-local")):
  q=ROOT/"build"/n;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
 dol=Dol(ROOT/"baserom.dol");functions={NAME:(ADDRESS,"gpr")};orig=PowerPCMachine(dol,functions);cand=PowerPCMachine(dol,functions,elf=elf);rng=random.Random(0xCB93C);cases=[]
 for i in range(256):
  old=rng.getrandbits(32);value=[0,1,0xffffffff,0x80000000,rng.getrandbits(32)][i%5]
  for m in (orig,cand):m.cpu.mem_write(GLOBAL,old.to_bytes(4,"big"))
  result_o,msr_o=invoke(orig,value);result_c,msr_c=invoke(cand,value)
  global_o=int.from_bytes(orig.cpu.mem_read(GLOBAL,4),"big");global_c=int.from_bytes(cand.cpu.mem_read(GLOBAL,4),"big")
  if (result_o,global_o,msr_o)!=(result_c,global_c,msr_c):raise AssertionError(f"case {i}: DOL={(result_o,global_o,msr_o)} candidate={(result_c,global_c,msr_c)}")
  cases.append({"old":old,"new":value,"returned":result_o,"stored":global_o})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800CB93C_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800CB93C_candidates.cpp","research/func_800CB93C_candidate.ld","tools/verify_func_800CB93C.py")},"dependencies":["OSDisableInterrupts at 0x8008B060","OSRestoreInterrupts at 0x8008B088"],"scope":"256 DOL differential calls with varied old/new global values; return, stored global, stack, SDA, callee-saved GPRs and restored MSR compared."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"function":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
