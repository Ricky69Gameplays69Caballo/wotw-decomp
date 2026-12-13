"""Differentially verify the transformed-box bounds routine."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_14,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BCB68";START=0x800BCB68
A,B,MATRIX,MINIMUM,MAXIMUM=0x81300000,0x81300020,0x81300100,0x81300200,0x81300220
SCRATCH=0x801F930C
REPORT=ROOT/"build/research/renderer-transform-verification.json"
SOURCE=ROOT/"research/renderer_transform_candidates.cpp";LINKER=ROOT/"research/renderer_transform_candidates.ld"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def packed(values):return b"".join(struct.pack(">f",x) for x in values)
def f32(x):return struct.unpack(">f",struct.pack(">f",x))[0]
def setup(machine,case,seed):
 c=machine.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 c.reg_write(UC_PPC_REG_3,A);c.reg_write(UC_PPC_REG_4,B);c.reg_write(UC_PPC_REG_5,MATRIX);c.reg_write(UC_PPC_REG_6,MINIMUM);c.reg_write(UC_PPC_REG_7,MAXIMUM)
 a,b,matrix=case
 c.mem_write(A,packed(a));c.mem_write(B,packed(b));c.mem_write(MATRIX,packed(matrix))
 c.mem_write(MINIMUM,bytes([seed&255])*16);c.mem_write(MAXIMUM,bytes([(seed>>8)&255])*16)
 c.mem_write(SCRATCH,bytes((seed*7+i*11)&255 for i in range(0x24)))
def run(machine,original):
 c=machine.cpu;c.emu_start(START if original else machine.symbols[NAME],STOP,count=30000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(f"{NAME} stopped at {c.reg_read(UC_PPC_REG_PC):#x}")
 return (bytes(c.mem_read(MINIMUM,16)),bytes(c.mem_read(MAXIMUM,16)),bytes(c.mem_read(SCRATCH,0x24)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),c.reg_read(UC_PPC_REG_1))
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"renderer_transform_candidates")
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=[]
 # Directed corner/matrix fixtures include translation, reflection, shear, and axis permutations.
 corners=[([0.,0.,0.,0.],[1.,1.,1.,0.]),([-2.,3.,-4.,.25],[5.,-6.,7.,-.75]),([10.,-10.,2.,1.],[10.,-10.,2.,1.])]
 transforms=[[1.,0.,0.,2.,0.,1.,0.,-3.,0.,0.,1.,4.,0.,0.,0.,1.],[-1.,.5,0.,3.,.25,2.,-.5,-4.,0.,1.,.75,2.,.125,-.25,.5,1.], [0.,1.,0.,0.,0.,0.,1.,0.,1.,0.,0.,0.,1.,2.,3.,1.]]
 for i,(a,b) in enumerate(corners):
  for matrix in transforms:cases.append((a,b,matrix))
 rng=random.Random(0xBCB68)
 for i in range(512):
  f=lambda:f32(rng.uniform(-100.,100.))
  cases.append(([f(),f(),f(),f()],[f(),f(),f(),f()],[f() for _ in range(16)]))
 for i,case in enumerate(cases):
  for machine in (old,new):setup(machine,case,0xBCB68+i)
  original=run(old,True);candidate=run(new,False)
  if original!=candidate:
   raise AssertionError({"case":i,"inputs":case,"minimum":(original[0].hex(),candidate[0].hex()),"maximum":(original[1].hex(),candidate[1].hex()),"scratch":(original[2].hex(),candidate[2].hex()),"saved_regs":original[3]==candidate[3],"stack":(original[4],candidate[4])})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"scope":f"Complete 556-byte transformed-corner bounds routine compared in {len(cases)} pristine-DOL cases. Covered directed translations/reflections/shears/axis permutations and randomized corners/matrices. Compared both four-float outputs, all 0x24 bytes of matrix/corner scratch, callee-saved GPRs and stack. The existing 208-byte func_800B6E14 matrix-vector routine executed from the DOL in both runs.","dependencies":["func_800B6E14 matrix-vector multiply; executed identically from pristine DOL"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"routine":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
