"""Differentially verify the diagnostic gate, format call and report reset."""
import hashlib,json,os,random,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK,STOP
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_CR,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC

NAME="func_800C16A0";ADDRESS=0x800C16A0;SDA_BASE=0x802613A0;ENABLED=0x80259730;FORMAT=0x800F9304;PRINT=0x800C03A8
REPORT_PATH=ROOT/"build/research/func-800c16a0-verification.json";SOURCE=ROOT/"research/func_800C16A0_candidates.cpp";LINKER_SCRIPT=ROOT/"research/func_800C16A0_candidate.ld"
RESET_BASE=0x80204970;RESET_SIZE=0xF0;RESET_ZERO=(0x04,0x08,0x0C,0x10,0x14,0x18,0x1C,0x20,0x24,0xA4,0xAC,0xB0,0xB4,0xB8,0xCC,0xD0,0xD4,0xD8,0xDC,0xE0,0xE4,0xE8)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(m,enabled,initial):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,SDA_BASE);c.mem_write(ENABLED,enabled.to_bytes(4,"big"));c.mem_write(RESET_BASE,initial)
 trace=[]
 def hook(cpu,pc,size,user):
  if pc==PRINT:
   trace.append((cpu.reg_read(UC_PPC_REG_3),cpu.reg_read(UC_PPC_REG_CR)))
   cpu.reg_write(UC_PPC_REG_3,0xA6100000);cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,hook,begin=PRINT,end=PRINT)
 try:c.emu_start(m.symbols[NAME],STOP,count=2000)
 finally:c.hook_del(h)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise RuntimeError("wrapper failed to return")
 if c.reg_read(UC_PPC_REG_1)!=STACK or c.reg_read(UC_PPC_REG_13)!=SDA_BASE:raise AssertionError("stack/SDA not preserved")
 if any(c.reg_read(UC_PPC_REG_0+i)!=0 for i in range(14,32)):raise AssertionError("callee-saved GPR changed")
 return trace,bytes(c.mem_read(RESET_BASE,RESET_SIZE))
def main():
 REPORT_PATH.parent.mkdir(parents=True,exist_ok=True);REPORT_PATH.write_text('{"status":"not_verified"}\n',encoding="utf-8")
 zig,linker=load_default_tools();obj=ROOT/"build/research/func_800C16A0_candidates.o";elf=ROOT/"build/research/func_800C16A0_candidates.elf";env=os.environ.copy()
 for k,n in (("ZIG_GLOBAL_CACHE_DIR","func-800c16a0-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800c16a0-zig-local")):
  q=ROOT/"build"/n;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
 dol=Dol(ROOT/"baserom.dol");functions={NAME:(ADDRESS,None)};orig=PowerPCMachine(dol,functions);cand=PowerPCMachine(dol,functions,elf=elf);rng=random.Random(0xC16A0);cases=[]
 scenarios=[0,1,0xffffffff,0x80000000]+[rng.getrandbits(32) for _ in range(252)]
 for i,enabled in enumerate(scenarios):
  initial=bytes(rng.randrange(256) for _ in range(RESET_SIZE))
  trace_o,memory_o=invoke(orig,enabled,initial);trace_c,memory_c=invoke(cand,enabled,initial)
  expected=[] if enabled==0 else [(FORMAT,trace_o[0][1] if trace_o else 0)]
  if [x[0] for x in trace_o]!=([] if enabled==0 else [FORMAT]) or [x[0] for x in trace_c]!=([] if enabled==0 else [FORMAT]):raise AssertionError(f"case {i}: diagnostic call sequence mismatch: {trace_o}/{trace_c}")
  if enabled!=0 and (trace_o[0][0]!=trace_c[0][0] or (trace_o[0][1]&0x0F000000)!=(trace_c[0][1]&0x0F000000)):raise AssertionError(f"case {i}: format/varargs call context differs: {trace_o}/{trace_c}")
  if enabled==0 and (memory_o!=initial or memory_c!=initial):raise AssertionError(f"case {i}: disabled path changed report state")
  if enabled!=0:
   if memory_o!=memory_c:raise AssertionError(f"case {i}: report reset state differs")
   for offset in RESET_ZERO:
    if memory_o[offset:offset+4]!=b"\0\0\0\0":raise AssertionError(f"case {i}: reset word +{offset:#x} not cleared")
   if memory_o[0xEC:0xF0]!=b"\xff\xff\xff\xff":raise AssertionError(f"case {i}: error sentinel not set")
  cases.append({"enabled":enabled,"print_calls":len(trace_o),"report_memory_changed":memory_o!=initial})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800C16A0_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800C16A0_candidates.cpp","research/func_800C16A0_candidate.ld","tools/verify_func_800C16A0.py")},"dependencies":["func_800C03A8 at 0x800C03A8 (intercepted)","func_800C191C at 0x800C191C (executed from original DOL)"],"scope":"256 DOL cases compare zero/nonzero diagnostic gate, variadic format pointer and CR call context, and the actual 0xF0-byte report-reset block produced by func_800C191C; stack/SDA and callee-saved GPRs are checked. Only the print service is intercepted."}
 REPORT_PATH.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"function":NAME,"report":str(REPORT_PATH)},indent=2))
if __name__=="__main__":main()
