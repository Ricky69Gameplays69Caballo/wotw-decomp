"""Differentially verify the global-context dispatch wrapper."""
import hashlib,json,os,random,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK,STOP
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC

NAME="func_800C84BC";ADDRESS=0x800C84BC;TARGET=0x800C8434;SDA_BASE=0x802613A0;GLOBAL=0x802594CC
REPORT=ROOT/"build/research/func-800c84bc-verification.json";SOURCE=ROOT/"research/func_800C84BC_candidates.cpp";LINKER_SCRIPT=ROOT/"research/func_800C84BC_candidate.ld"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(machine,context,argument,result):
 c=machine.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,SDA_BASE);c.reg_write(UC_PPC_REG_3,argument)
 c.mem_write(GLOBAL,context.to_bytes(4,"big"));seen=[]
 def hook(cpu,pc,size,user):
  if pc==TARGET:
   seen.append((cpu.reg_read(UC_PPC_REG_3),cpu.reg_read(UC_PPC_REG_4)))
   cpu.reg_write(UC_PPC_REG_3,result);cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,hook,begin=TARGET,end=TARGET)
 try:c.emu_start(machine.symbols[NAME],STOP,count=1000)
 finally:c.hook_del(h)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise RuntimeError("wrapper did not return")
 if c.reg_read(UC_PPC_REG_1)!=STACK or c.reg_read(UC_PPC_REG_13)!=SDA_BASE:raise AssertionError("stack/SDA not preserved")
 if any(c.reg_read(UC_PPC_REG_0+i)!=0 for i in range(14,32)):raise AssertionError("callee-saved GPR changed")
 return c.reg_read(UC_PPC_REG_3),seen,c.reg_read(UC_PPC_REG_MSR)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
 zig,linker=load_default_tools();obj=ROOT/"build/research/func_800C84BC_candidates.o";elf=ROOT/"build/research/func_800C84BC_candidates.elf";env=os.environ.copy()
 for k,n in (("ZIG_GLOBAL_CACHE_DIR","func-800c84bc-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800c84bc-zig-local")):
  q=ROOT/"build"/n;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
 dol=Dol(ROOT/"baserom.dol");functions={NAME:(ADDRESS,None)};orig=PowerPCMachine(dol,functions);cand=PowerPCMachine(dol,functions,elf=elf);rng=random.Random(0xC84BC);cases=[]
 for i in range(256):
  context=rng.getrandbits(32);argument=rng.getrandbits(32);stub_result=rng.getrandbits(32)
  out_o,calls_o,msr_o=run(orig,context,argument,stub_result);out_c,calls_c,msr_c=run(cand,context,argument,stub_result)
  expected=[(context,argument)]
  if out_o!=out_c or calls_o!=expected or calls_c!=expected or msr_o!=msr_c:raise AssertionError(f"case {i}: return {out_o:#x}/{out_c:#x}, calls {calls_o}/{calls_c}, MSR {msr_o:#x}/{msr_c:#x}")
  cases.append({"context":context,"argument":argument,"return":out_o})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800C84BC_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800C84BC_candidates.cpp","research/func_800C84BC_candidate.ld","tools/verify_func_800C84BC.py")},"dependencies":["func_800C8434 at 0x800C8434 (intercepted after checking forwarded args)"],"scope":"256 DOL comparisons check global context load, dispatch argument order, single-call behavior, return propagation, stack, SDA, callee-saved GPRs and MSR. The callee is intercepted consistently in both runs."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"function":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
