"""Differentially verify the render-record partition routine."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_14,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BCD94";START=0x800BCD94;ARRAY=0x81300000;BASEPTR=0x801F933C;GLOBALS=0x801F92A8
REPORT=ROOT/"build/research/renderer-partition-verification.json"
SOURCE=ROOT/"research/renderer_partition_candidates.cpp";LINKER=ROOT/"research/renderer_partition_candidates.ld"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def make_records(values,seed):
 out=bytearray()
 for i,v in enumerate(values):
  ptr=(seed*0x10201+i*0x10001)&0xffffffff
  out+=struct.pack(">If",ptr,v)
 return bytes(out)
def setup(machine,case,seed):
 c=machine.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 first,last,values=case;c.reg_write(UC_PPC_REG_3,first);c.reg_write(UC_PPC_REG_4,last)
 c.mem_write(ARRAY,make_records(values,seed));c.mem_write(BASEPTR,struct.pack(">I",ARRAY))
 c.mem_write(GLOBALS,struct.pack(">4I",*(rng.getrandbits(32) for _ in range(4))))
def run(machine,original,n):
 c=machine.cpu;c.emu_start(START if original else machine.symbols[NAME],STOP,count=30000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(f"{NAME} stopped at {c.reg_read(UC_PPC_REG_PC):#x}")
 return (c.reg_read(UC_PPC_REG_3),bytes(c.mem_read(ARRAY,n*8)),bytes(c.mem_read(GLOBALS,16)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),c.reg_read(UC_PPC_REG_1))
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"renderer_partition_candidates")
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=[]
 directed=[-10.,-1.,-0.,0.,1.,10.,float('inf'),-float('inf')]
 for n in (1,2,3,8,16,31,64):
  for j in range(80):
   vals=[directed[(j+i*3)%len(directed)] if j<18 else float(((i*7+j*3)%13)-6) for i in range(n)]
   first=j%n;last=(n-1 if j%3 else max(first,n//2))
   if j%10==0:first,last=last,first
   cases.append((first,last,vals))
 rng=random.Random(0xBCD94)
 for j in range(512):
  n=rng.randrange(1,65);vals=[]
  for i in range(n):
   if rng.randrange(20)==0:vals.append(rng.choice([float('inf'),-float('inf'),0.0,-0.0]))
   else:vals.append(struct.unpack(">f",struct.pack(">f",rng.uniform(-100.,100.)))[0])
  first=rng.randrange(n);last=rng.randrange(n)
  cases.append((first,last,vals))
 for i,case in enumerate(cases):
  for machine in (old,new):setup(machine,case,0xBCD94+i)
  
  try:a=run(old,True,len(case[2]))
  except Exception as e:raise RuntimeError({"case":i,"indices":case[:2],"values":case[2],"error":str(e)})
  try:b=run(new,False,len(case[2]))
  except Exception as e:raise RuntimeError({"candidate_case":i,"indices":case[:2],"values":case[2],"error":str(e)})
  if a!=b:raise AssertionError({"case":i,"indices":case[:2],"values":case[2],"return":(a[0],b[0]),"records":(a[1].hex(),b[1].hex()),"globals":(a[2].hex(),b[2].hex()),"saved_regs":a[3]==b[3],"stack":(a[4],b[4])})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"scope":f"Complete render-record partition routine compared in {len(cases)} pristine-DOL cases across singleton, ordered, reversed, duplicate, finite, infinity and signed-zero data. Compared partition index, raw record bytes, cursor/pivot/temp globals, callee-saved GPRs and stack.","dependencies":[],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"routine":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
