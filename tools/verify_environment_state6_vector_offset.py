"""Verify the state-6 vector-axis offset fragment against the original DOL."""
import hashlib,json,random,struct,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_FPR1,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_CR,UC_PPC_REG_14,UC_PPC_REG_31
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME,START,JOIN='Func80031FBCState6VectorOffset',0x80032768,0x80032890
OBJ,SUB=0x81300000,0x81400000
REPORT=ROOT/'build/research/environment-state6-vector-offset-verification.json'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(machine,original,flags,values,seed):
 c=machine.cpu
 for i in range(32): c.reg_write(UC_PPC_REG_0+i,(0xE3000000|(i<<12)|seed)&0xffffffff)
 for i in range(32): c.reg_write(UC_PPC_REG_FPR1+i,0x3FF0000000000000+i+seed)
 c.reg_write(UC_PPC_REG_1,STACK-0xF8 if original else STACK); c.reg_write(UC_PPC_REG_LR,JOIN if original else STOP); c.reg_write(UC_PPC_REG_MSR,0x2000); c.reg_write(UC_PPC_REG_CR,2)
 obj=bytearray(0x1C00); obj[0x1B94:0x1B98]=struct.pack('>I',SUB); obj[0x1B78:0x1B84]=struct.pack('>3f',*values)
 sub=bytearray(0x100); sub[0x7A]=flags
 c.mem_write(OBJ,bytes(obj)); c.mem_write(SUB,bytes(sub))
 c.reg_write(UC_PPC_REG_31,OBJ)
 c.reg_write(UC_PPC_REG_FPR1+28,0x4330000080000000)
 c.reg_write(UC_PPC_REG_FPR1+29,0)
 if original:
  c.hook_add(UC_HOOK_CODE,lambda cpu,a,z,d:cpu.reg_write(UC_PPC_REG_PC,STOP),begin=JOIN,end=JOIN)
  entry=START
 else:
  c.reg_write(UC_PPC_REG_3,OBJ); entry=machine.symbols[NAME]
 c.ctl_flush_tb(); c.emu_start(entry,STOP,count=2000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP: raise AssertionError(f'failed to stop at join, pc={c.reg_read(UC_PPC_REG_PC):#x}')
 return (bytes(c.mem_read(OBJ,0x1C00)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),tuple(c.reg_read(UC_PPC_REG_FPR1+i-1) for i in range(25,32)),c.reg_read(UC_PPC_REG_CR)&3)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol'); zig,link=load_default_tools(); elf,commands=compile_cpp(zig,link,'environment_state6_vector_offset')
 original=PowerPCMachine(dol,{'original':(START,None)}); candidate=PowerPCMachine(dol,{NAME:(0,None)},elf=elf)
 rng=random.Random(0x32768); patterns=[(-100.0,0.0,12.5),(0.0,-0.0,1.0),(3.402823466e38,-3.402823466e38,42.0)]
 cases=0
 for flags in range(256):
  for pi in range(4):
   vals=patterns[pi] if pi<3 else tuple(rng.uniform(-1e5,1e5) for _ in range(3))
   a=run(original,True,flags,vals,cases); b=run(candidate,False,flags,vals,cases)
   if a!=b: raise AssertionError(f'case {cases}, flags={flags:#x}, values={vals}: mismatch')
   cases+=1
 src=ROOT/'research/environment_state6_vector_offset.cpp'; ld=ROOT/'research/environment_state6_vector_offset.ld'; vf=Path(__file__)
 report={'status':'passed','dol_sha1':dol.sha1,'cases':cases,'scope':'Pristine-DOL func_80031FBC state-6 vector offset/update path from 0x80032768 through join 0x80032890. Exhaustively checks all 256 subobject flag bytes, axis selection, signed offset classes (2/15/30/0), component zeroing, and representative finite float inputs. Assumes the enclosing state comparison has selected state 6 (CR7 equal). Later state classification, collision, physics and side effects are excluded. Compares full object bytes, callee-saved GPR/FPR state and CR7 EQ bit.','candidate_symbol':NAME,'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(src.relative_to(ROOT)):sha(src),str(ld.relative_to(ROOT)):sha(ld),str(vf.relative_to(ROOT)):sha(vf)},'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'compile_commands':commands}
 REPORT.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps({'status':'passed','cases':cases,'report':str(REPORT)},indent=2))
if __name__=='__main__':main()



