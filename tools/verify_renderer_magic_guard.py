"""Verify the renderer matrix initialization guard and its error calls."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_14,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BCF18";START=0x800BCF18;OSREPORT=0x8008A9B4;PPCHALT=0x80088400;MAGIC=0x801FA384;MESSAGE=0x800F86D8
REPORT=ROOT/"build/research/renderer-magic-guard-verification.json"
SOURCE=ROOT/"research/renderer_magic_guard_candidates.cpp";LINKER=ROOT/"research/renderer_magic_guard_candidates.ld"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(machine,value,seed):
 c=machine.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 c.mem_write(MAGIC,struct.pack(">I",value))
def run(machine,original):
 c=machine.cpu;calls=[]
 def skip(uc,address,size,data):
  calls.append((address,uc.reg_read(UC_PPC_REG_3)))
  uc.reg_write(UC_PPC_REG_3,0);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 hooks=[c.hook_add(UC_HOOK_CODE,skip,begin=target,end=target) for target in (OSREPORT,PPCHALT)]
 c.ctl_flush_tb();c.emu_start(START if original else machine.symbols[NAME],STOP,count=10000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(f"{NAME} stopped at {c.reg_read(UC_PPC_REG_PC):#x}")
 result=(tuple(calls),c.reg_read(UC_PPC_REG_3),bytes(c.mem_read(MAGIC,4)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),c.reg_read(UC_PPC_REG_1))
 for hook in hooks:c.hook_del(hook)
 return result
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"renderer_magic_guard_candidates")
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 values=[0,0x12345678,0xffffffff,0x12345679]+[random.Random(i*19+17).getrandbits(32) for i in range(124)]
 for i,value in enumerate(values):
  for machine in (old,new):setup(machine,value,0xBCF18+i)
  a=run(old,True);b=run(new,False)
  if a!=b:raise AssertionError({"case":i,"magic":hex(value),"original":a,"candidate":b,"expected_message":hex(MESSAGE)})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(values)},"per_function_addresses":{NAME:START},"scope":f"Complete 72-byte guard routine compared in {len(values)} pristine-DOL cases with correct, incorrect, and randomized magic values. OSReport and PPCHalt were intercepted identically and checked for call order and format argument; compared return GPR, global magic, callee-saved GPRs and stack.","dependencies":["OSReport and PPCHalt; intercepted identically to contain the halt path"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(values),"routine":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
