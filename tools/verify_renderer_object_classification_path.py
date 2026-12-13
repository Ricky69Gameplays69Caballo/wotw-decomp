"""Differentially verify render-list queue classification and insertion."""
import hashlib,itertools,json,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_31,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="PSRRenderListClassifyRecordPath";START=0x800B8BD8;END=0x800B8D20
RECORD,ACTOR,CHILD=0x81300000,0x81400000,0x81410000
COUNTS,PARENT=0x80188810,0x80188730
PTRS=(0x81500000,0x81508000,0x81510000,0x81518000,0x81520000)
ARRAY_BYTES=0x7000
REPORT=ROOT/"build/research/renderer-object-classification-path-verification.json"
SOURCE=ROOT/"research/renderer_object_classification_path.cpp";LINKER=ROOT/"research/renderer_object_classification_path.ld"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(machine,actor_flags,record_flags,record_byte,child_ptr,count,seed):
 c=machine.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_31,RECORD)
 c.mem_write(COUNTS,struct.pack(">6I",*([count]*6)))
 c.mem_write(PARENT,struct.pack(">I",0x81234567))
 c.mem_write(0x8018882C,struct.pack(">I",PTRS[0]));c.mem_write(0x80188830,struct.pack(">I",PTRS[1]))
 c.mem_write(0x80188834,struct.pack(">I",PTRS[2]));c.mem_write(0x80188838,struct.pack(">I",PTRS[3]))
 c.mem_write(0x801F7BCC,struct.pack(">I",PTRS[4]))
 c.mem_write(RECORD,bytes(0x200));c.mem_write(RECORD,struct.pack(">I",ACTOR));c.mem_write(RECORD+0x0C,struct.pack(">I",record_flags));c.mem_write(RECORD+0x90,bytes([record_byte]));c.mem_write(RECORD+0x94,struct.pack(">I",child_ptr));c.mem_write(RECORD+0x98,struct.pack(">I",0xAABBCCDD))
 c.mem_write(ACTOR,bytes(0x100));c.mem_write(ACTOR+0x30,bytes([actor_flags]))
 c.mem_write(CHILD,bytes(0x200))
 for ptr in PTRS:c.mem_write(ptr,bytes((seed+j)&0xff for j in range(ARRAY_BYTES)))
def run_original(machine):
 c=machine.cpu;route=[]
 def stop(uc,address,size,data):route.append(address);uc.emu_stop()
 h=c.hook_add(UC_HOOK_CODE,stop,begin=END,end=END);c.ctl_flush_tb();c.emu_start(START,0,count=5000);pc=c.reg_read(UC_PPC_REG_PC);c.hook_del(h)
 if pc!=END:raise AssertionError(f"original path stopped at {pc:#x}")
 return c.reg_read(UC_PPC_REG_3),bytes(c.mem_read(COUNTS,0x2c)),bytes(c.mem_read(RECORD+0x98,4)),tuple(bytes(c.mem_read(ptr,ARRAY_BYTES)) for ptr in PTRS)
def run_candidate(machine):
 c=machine.cpu;c.reg_write(UC_PPC_REG_3,RECORD);c.ctl_flush_tb();c.emu_start(machine.symbols[NAME],STOP,count=5000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError("candidate path did not return")
 return c.reg_read(UC_PPC_REG_3),bytes(c.mem_read(COUNTS,0x2c)),bytes(c.mem_read(RECORD+0x98,4)),tuple(bytes(c.mem_read(ptr,ARRAY_BYTES)) for ptr in PTRS)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"renderer_object_classification_path")
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=0
 for actor_flags,record_flags,record_byte,child_ptr,count,seed in itertools.product((0,1,2,3,4,255),(0,0x08000000),(0,1,255),(0,CHILD),(0,1,2999,3000,3001),(1,2)):
  for m in (old,new):setup(m,actor_flags,record_flags,record_byte,child_ptr,count,seed)
  a=run_original(old);b=run_candidate(new)
  if a!=b:raise AssertionError({"inputs":(actor_flags,record_flags,record_byte,child_ptr,count),"original_return":a[0],"candidate_return":b[0],"original_counts":a[1].hex(),"candidate_counts":b[1].hex(),"original_record":a[2].hex(),"candidate_record":b[2].hex(),"array_heads_original":[aa[:16].hex() for aa in a[3]],"array_heads_candidate":[bb[:16].hex() for bb in b[3]],"array_diffs":[[(i,x,y) for i,(x,y) in enumerate(zip(aa,bb)) if x!=y][:4] for aa,bb in zip(a[3],b[3])]})
  cases+=1
 report={"status":"passed","dol_sha1":dol.sha1,"path_cases":cases,"original_path":{"start":START,"end":END},"candidate_symbol":NAME,
  "scope":f"{cases} pristine-DOL cases for PSR_ClipAndAddObjectToRenderList's complete queue-selection/insertion block. Compares return register, all six queue counts, special parent fallback pointer, and 0x7000 bytes in each of five target arrays. This is path-level coverage; parent routine remains assembly-backed.",
  "elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":cases,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()




