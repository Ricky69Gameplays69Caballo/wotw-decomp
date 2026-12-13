"""Differentially verify the complete front-end initialization dispatcher."""
import hashlib,json,os,random,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK,STOP
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC

NAME="func_800CA040";ADDRESS=0x800CA040;SDA_BASE=0x802613A0;VERSION=0x80259888
SERVICES=[0x80088F94,0x800CA14C,0x800CC860,0x800CBD84,0x800CA5B0,0x800CB138,0x800CB544]
REPORT=ROOT/"build/research/func-800ca040-verification.json";SOURCE=ROOT/"research/func_800CA040_candidates.cpp";LINKER_SCRIPT=ROOT/"research/func_800CA040_candidate.ld"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(m,version,argument):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,SDA_BASE);c.reg_write(UC_PPC_REG_3,argument);c.mem_write(VERSION,version.to_bytes(4,"big"))
 trace=[]
 def hook(cpu,pc,size,user):
  if pc in SERVICES:
   trace.append((pc,cpu.reg_read(UC_PPC_REG_3),cpu.reg_read(UC_PPC_REG_4),cpu.reg_read(UC_PPC_REG_5)))
   cpu.reg_write(UC_PPC_REG_3,(0xA5000000|SERVICES.index(pc)))
   cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,hook)
 try:c.emu_start(m.symbols[NAME],STOP,count=2000)
 finally:c.hook_del(h)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise RuntimeError("dispatcher did not return")
 if c.reg_read(UC_PPC_REG_1)!=STACK or c.reg_read(UC_PPC_REG_13)!=SDA_BASE:raise AssertionError("stack/SDA not preserved")
 if any(c.reg_read(UC_PPC_REG_0+i)!=0 for i in range(14,32)):raise AssertionError("callee-saved GPR changed")
 return trace,c.reg_read(UC_PPC_REG_3),bytes(c.mem_read(VERSION,4))
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
 zig,linker=load_default_tools();obj=ROOT/"build/research/func_800CA040_candidates.o";elf=ROOT/"build/research/func_800CA040_candidates.elf";env=os.environ.copy()
 for k,n in (("ZIG_GLOBAL_CACHE_DIR","func-800ca040-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800ca040-zig-local")):
  q=ROOT/"build"/n;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
 dol=Dol(ROOT/"baserom.dol");functions={NAME:(ADDRESS,None)};orig=PowerPCMachine(dol,functions);cand=PowerPCMachine(dol,functions,elf=elf);rng=random.Random(0xCA040);cases=[]
 for i in range(256):
  version=rng.getrandbits(32);argument=rng.getrandbits(32)
  trace_o,ret_o,mem_o=invoke(orig,version,argument);trace_c,ret_c,mem_c=invoke(cand,version,argument)
  if [x[0] for x in trace_o]!=SERVICES or [x[0] for x in trace_c]!=SERVICES:raise AssertionError(f"case {i}: service order differs: {trace_o}/{trace_c}")
  if trace_o[0][1]!=version or trace_c[0][1]!=version or trace_o[-1][1]!=argument or trace_c[-1][1]!=argument:raise AssertionError(f"case {i}: forwarded values differ: {trace_o}/{trace_c}")
  if ret_o!=ret_c or ret_o!=0xA5000000+len(SERVICES)-1 or mem_o!=version.to_bytes(4,"big") or mem_c!=mem_o:raise AssertionError(f"case {i}: return or version state mismatch")
  cases.append({"version":version,"argument":argument,"service_order":[hex(x[0]) for x in trace_o]})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800CA040_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800CA040_candidates.cpp","research/func_800CA040_candidate.ld","tools/verify_func_800CA040.py")},"dependencies":[hex(x) for x in SERVICES],"scope":"256 DOL runs compare the ordered seven-service initialization dispatch, version-global argument, final input argument, return register, stack/SDA, and callee-saved GPRs. All service bodies are intercepted identically to isolate this wrapper."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"function":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
