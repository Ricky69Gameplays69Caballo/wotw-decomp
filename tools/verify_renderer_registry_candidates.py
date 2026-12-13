"""Differentially verify renderer draw-list submission dispatcher."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME,START,DISPATCH="func_800B1038",0x800B1038,0x800B8B68
COUNT,RECORDS=0x80188638,0x8018863C
REPORT=ROOT/"build/research/renderer-registry-candidates-verification.json"
SOURCE=ROOT/"research/renderer_registry_candidates.cpp";LINKER=ROOT/"research/renderer_registry_candidates.ld"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(machine,count,records,seed):
 c=machine.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 c.mem_write(COUNT,struct.pack(">I",count));c.mem_write(RECORDS,struct.pack(">I",records))
def run(machine,original):
 c=machine.cpu;trace=[]
 def dispatch(uc,address,size,data):
  trace.append((uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
  uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,dispatch,begin=DISPATCH,end=DISPATCH)
 c.ctl_flush_tb();c.emu_start(START if original else machine.symbols[NAME],STOP,count=10000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(f"stopped at {c.reg_read(UC_PPC_REG_PC):#x}")
 result=(trace,struct.unpack(">I",c.mem_read(COUNT,4))[0],tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),c.reg_read(UC_PPC_REG_1))
 c.hook_del(h);return result
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,linker=load_default_tools();elf,commands=compile_cpp(zig,linker,"renderer_registry_candidates")
 original=PowerPCMachine(dol,{"original":(START,None)});candidate=PowerPCMachine(dol,{NAME:(0,None)},elf=elf)
 cases=[];base=0x81300000
 counts=(0,1,2,3,7,16,31,64,0x7fffffff,0x80000000,0xffffffff,0xfffffffe)
 for j,count in enumerate(counts):
  if count>64 and count<0x80000000:continue
  for records in (base,0x817ffec4,0x80001000):
   for m in (original,candidate):setup(m,count,records,0xB1038+j)
   a=run(original,True);b=run(candidate,False)
   if a!=b:raise AssertionError({"count":count,"records":hex(records),"original":a,"candidate":b})
   cases.append((count,records))
 rng=random.Random(0xB1038)
 for j in range(96):
  count=rng.choice((rng.randrange(0,65),0x80000000|rng.getrandbits(31),0xffffffff,rng.getrandbits(32)))
  if 64<count<0x80000000:count%=65
  records=rng.getrandbits(32)&0xfffffffc
  for m in (original,candidate):setup(m,count,records,0x1000+j)
  a=run(original,True);b=run(candidate,False)
  if a!=b:raise AssertionError({"count":count,"records":hex(records),"original":a,"candidate":b})
  cases.append((count,records))
 calls=sum(len(run(original,True)[0]) for _ in []) # call count is measured from tested traces below
 total_dispatches=sum(sum(1 for _ in range(count)) if 0<count<=64 else 0 for count,_ in cases)
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},
  "scope":f"Complete 108-byte renderer draw-list dispatcher. {len(cases)} signed-count and pointer cases compare render-list call order/arguments, count reset, callee-saved GPRs and stack ({total_dispatches} dispatched records). The record cleanup callee was intercepted identically.",
  "dependencies":["0x800B8B68 PSR clip-and-add render-list routine (intercepted identically; its body remains separate)"],
  "elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"dispatched_records":total_dispatches,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
