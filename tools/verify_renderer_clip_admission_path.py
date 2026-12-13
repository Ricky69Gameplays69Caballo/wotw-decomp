"""Differentially verify the render-list admission gate path."""
import hashlib,json,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_31,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="PSRClipAdmissionGatePath";START=0x800B8B78;CONTINUE=0x800B8BD8;REJECT=0x800B8D20;CHECK=0x800BC4E4
ENABLED=0x801887F8;RECORD=0x81300000;CHILD=0x81400000
REPORT=ROOT/"build/research/renderer-clip-admission-path-verification.json"
SOURCE=ROOT/"research/renderer_clip_admission_path.cpp";LINKER=ROOT/"research/renderer_clip_admission_path.ld"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(machine,enabled,child_ptr,flags):
 c=machine.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 c.mem_write(ENABLED,struct.pack(">I",enabled));c.mem_write(RECORD,bytes(0x200));c.mem_write(RECORD+0x94,struct.pack(">I",child_ptr))
 c.mem_write(CHILD,bytes(0x200));c.mem_write(CHILD+0xEA,struct.pack(">H",flags))
def original(machine,check_result):
 c=machine.cpu;calls=[];route=[]
 def check(uc,address,size,data):
  calls.append(uc.reg_read(UC_PPC_REG_3));uc.reg_write(UC_PPC_REG_3,check_result);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 def stop(uc,address,size,data):route.append(address);uc.emu_stop()
 h1=c.hook_add(UC_HOOK_CODE,check,begin=CHECK,end=CHECK);h2=c.hook_add(UC_HOOK_CODE,stop,begin=CONTINUE,end=CONTINUE);h3=c.hook_add(UC_HOOK_CODE,stop,begin=REJECT,end=REJECT)
 c.ctl_flush_tb();c.reg_write(UC_PPC_REG_4,RECORD);c.emu_start(START,0,count=2000)
 pc=c.reg_read(UC_PPC_REG_PC)
 for h in (h1,h2,h3):c.hook_del(h)
 if pc not in (CONTINUE,REJECT):raise AssertionError(f"original gate stopped at {pc:#x}")
 return (pc==CONTINUE),calls,pc
def candidate(machine,check_result):
 c=machine.cpu;calls=[]
 def check(uc,address,size,data):
  calls.append(uc.reg_read(UC_PPC_REG_3));uc.reg_write(UC_PPC_REG_3,check_result);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,check,begin=CHECK,end=CHECK);c.ctl_flush_tb();c.reg_write(UC_PPC_REG_3,RECORD);c.emu_start(machine.symbols[NAME],STOP,count=1000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError("candidate gate did not return")
 result=(c.reg_read(UC_PPC_REG_3)!=0,calls)
 c.hook_del(h);return result
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,linker=load_default_tools();elf,commands=compile_cpp(zig,linker,"renderer_clip_admission_path")
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf);cases=0
 for enabled in (0,1,2,0xffffffff):
  for child_ptr in (0,CHILD):
   for flags in (0,0x20,0xFFFF):
    for result in (0,1,0x80000000,0xffffffff):
     for m in (old,new):setup(m,enabled,child_ptr,flags)
     expected=original(old,result);actual=candidate(new,result)
     if actual!=(expected[0],expected[1]):raise AssertionError({"inputs":(enabled,child_ptr,flags,result),"original":expected,"candidate":actual})
     cases+=1
 report={"status":"passed","dol_sha1":dol.sha1,"path_cases":cases,"original_path":{"start":START,"continue_endpoint":CONTINUE,"reject_endpoint":REJECT,"external_check":CHECK},"candidate_symbol":NAME,
  "scope":f"{cases} pristine-DOL cases for the first admission block of PSR_ClipAndAddObjectToRenderList. Compares continue/reject endpoint and the optional clip-check call argument/result path. This is path-level evidence only; parent routine remains assembly-backed.",
  "elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":cases,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
