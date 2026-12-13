"""Differential verification for the event-bank async-load dispatcher."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9,UC_PPC_REG_10,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BD340";START=0x800BD340;CONTEXT=0x80254840;BUFFER=0x81310000;CALLBACK=0x8000F4C8
SOURCE=ROOT/"research/event_bank_loader_candidates.cpp";LINKER=ROOT/"research/event_bank_loader_candidates.ld";REPORT=ROOT/"build/research/event-bank-dispatch-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def be32(v):return struct.pack(">I",v&0xffffffff)
def run(machine,original,case):
 flag,result,seed=case;c=machine.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
 state=bytearray((seed*11+i*17)&255 for i in range(0x338))
 for off,val in ((0x300,flag),(0x30c,CALLBACK),(0x310,CALLBACK),(0x320,BUFFER)):
  state[off:off+4]=be32(val)
 c.mem_write(CONTEXT,bytes(state));c.mem_write(BUFFER,bytes(0x100))
 calls=[]
 def hook(uc,address,size,data):
  if address==0x800BF2B8:
   calls.append(("initialize",));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if address==CALLBACK:
   calls.append(("callback",tuple(uc.reg_read(r) for r in (UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5))))
   uc.reg_write(UC_PPC_REG_3,result);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if address==0x800BF340:
   calls.append(("failed-load",));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if address==0x800BD1E0:
   calls.append(("advance",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
 h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb()
 c.emu_start(START if original else machine.symbols[NAME],STOP,count=100000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
 out=(tuple(calls),bytes(c.mem_read(CONTEXT,0x338)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_3))
 c.hook_del(h);return out
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"event_bank_loader_candidates")
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=[(flag,result,0xBD340+i) for i,(flag,result) in enumerate([(0,0),(0,1),(1,0),(1,1)])]
 rng=random.Random(0xBD340)
 for i in range(64):cases.append((rng.randrange(2),rng.randrange(2),0xBD340+i+4))
 for case in cases:
  a=run(old,True,case);b=run(new,False,case)
  if a!=b:raise AssertionError({"case":case,"calls_original":a[0],"calls_candidate":b[0],"context_equal":a[1]==b[1],"saved_equal":a[2]==b[2],"stack":(a[3],b[3]),"r3":(a[4],b[4])})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"scope":f"Complete 124-byte async-load dispatcher compared in {len(cases)} pristine-DOL cases, crossing active/inactive load states and zero/nonzero callback results. Compared initialization/callback/failed-load/advance call traces, full 0x338-byte loader context, callee-saved GPRs, stack, and return register. Callback and three downstream routine boundaries were intercepted identically in both executions.","dependencies":["func_800BF2B8, callback, func_800BF340, and func_800BD1E0 intercepted at matching boundaries"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"routine":NAME},indent=2))
if __name__=="__main__":main()

