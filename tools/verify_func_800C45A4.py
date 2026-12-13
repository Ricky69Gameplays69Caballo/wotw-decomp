"""Differentially verify the front-end resource-release wrapper."""
import hashlib,json,os,random,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK,STOP
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC

NAME="func_800C45A4";ADDRESS=0x800C45A4;OBJECT=0x81610000;CALLS={0x800CCB28:"set_active",0x800CEC64:"release_resource"}
REPORT=ROOT/"build/research/func-800c45a4-verification.json";SOURCE=ROOT/"research/func_800C45A4_candidates.cpp";LINKER_SCRIPT=ROOT/"research/func_800C45A4_candidate.ld"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(machine,object_arg,initial):
 c=machine.cpu;c.mem_write(OBJECT,initial)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_3,object_arg)
 trace=[]
 def hook(cpu,pc,size,user):
  if pc in CALLS:
   trace.append((CALLS[pc],cpu.reg_read(UC_PPC_REG_3),cpu.reg_read(UC_PPC_REG_4)))
   cpu.reg_write(UC_PPC_REG_3,0x76543210);cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,hook)
 try:c.emu_start(machine.symbols[NAME],STOP,count=1000)
 finally:c.hook_del(h)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise RuntimeError("routine did not return")
 if c.reg_read(UC_PPC_REG_1)!=STACK:raise AssertionError("stack not restored")
 return trace,bytes(c.mem_read(OBJECT,len(initial))),c.reg_read(UC_PPC_REG_MSR)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
 zig,linker=load_default_tools();obj=ROOT/"build/research/func_800C45A4_candidates.o";elf=ROOT/"build/research/func_800C45A4_candidates.elf";env=os.environ.copy()
 for k,n in (("ZIG_GLOBAL_CACHE_DIR","func-800c45a4-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800c45a4-zig-local")):
  q=ROOT/"build"/n;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
 dol=Dol(ROOT/"baserom.dol");functions={NAME:(ADDRESS,None)};orig=PowerPCMachine(dol,functions);cand=PowerPCMachine(dol,functions,elf=elf);rng=random.Random(0xC45A4);cases=[]
 scenarios=[(0,0,0),(OBJECT,0,0),(OBJECT,1,0),(OBJECT,0x80000000,0xffffffff)]+[(OBJECT,rng.getrandbits(32),rng.getrandbits(32)) for _ in range(252)]
 for i,(arg,resource,parameter) in enumerate(scenarios):
  initial=bytearray(rng.randrange(256) for _ in range(0x100))
  if arg: initial[4:8]=resource.to_bytes(4,"big");initial[0x8c:0x90]=parameter.to_bytes(4,"big")
  old=bytes(initial);trace_o,memory_o,msr_o=invoke(orig,arg,old);trace_c,memory_c,msr_c=invoke(cand,arg,old)
  expected=[] if arg==0 or resource==0 else [("set_active",resource,1),("release_resource",resource,parameter)]
  if trace_o!=trace_c or trace_o!=expected or memory_o!=memory_c or memory_o!=old or msr_o!=msr_c:raise AssertionError(f"case {i}: traces DOL={trace_o} candidate={trace_c} expected={expected}")
  cases.append({"case":i,"object":arg,"resource":resource,"parameter":parameter,"calls":trace_o})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800C45A4_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800C45A4_candidates.cpp","research/func_800C45A4_candidate.ld","tools/verify_func_800C45A4.py")},"dependencies":["func_800CCB28 at 0x800CCB28 (intercepted)","func_800CEC64 at 0x800CEC64 (intercepted)"],"scope":"256 DOL differential cases cover null object, empty resource, nonzero resource and varied parameters; call order/arguments, no object writes, stack and MSR compared. Both service callees are intercepted consistently."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"function":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
