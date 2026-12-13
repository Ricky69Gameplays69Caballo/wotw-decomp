"""Verify the complete frontend initialization wrapper call sequence."""
import hashlib,json,random,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_FPR1,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME,START='func_800ABF90',0x800ABF90
SERVICES=(0x8008B428,0x8008B0AC,0x8008B4B0)
REPORT=ROOT/'build/research/frontend-bootstrap-wrapper-verification.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(machine,original,seed):
 c=machine.cpu;trace=[];rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 for i in range(32):c.reg_write(UC_PPC_REG_FPR1+i,rng.getrandbits(64))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 def hook(i):
  argc=(1,2,1)[i]
  def cb(cpu,address,size,data):
   trace.append((address,tuple(cpu.reg_read(UC_PPC_REG_3+j) for j in range(argc))))
   cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))
  return cb
 for i,address in enumerate(SERVICES):c.hook_add(UC_HOOK_CODE,hook(i),begin=address,end=address)
 entry=START if original else machine.symbols[NAME]
 c.ctl_flush_tb();c.emu_start(entry,STOP,count=1000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError('wrapper did not return')
 preserved=(tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),tuple(c.reg_read(UC_PPC_REG_FPR1+i-1) for i in range(14,32)),c.reg_read(UC_PPC_REG_1))
 return trace,preserved
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'frontend_bootstrap_wrapper_candidates')
 original=PowerPCMachine(dol,{'original':(START,None)});candidate=PowerPCMachine(dol,{NAME:(0,None)},elf=elf)
 cases=[]
 for seed in range(32):
  a=run(original,True,0xABF90+seed);b=run(candidate,False,0xABF90+seed)
  if a!=b:raise AssertionError(f'case {seed}: original={a}, candidate={b}')
  cases.append(seed)
 src=ROOT/'research/frontend_bootstrap_wrapper_candidates.cpp';ld=ROOT/'research/frontend_bootstrap_wrapper_candidates.ld';vf=Path(__file__)
 report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':'Complete 64-byte func_800ABF90 frontend initialization wrapper. Compares all three external calls in order and their actual integer arguments, plus preserved GPR/FPR state and stack across 32 seeded register contexts. Each external service is intercepted at its call boundary; the routine contains no other observed memory effects.','dependencies':['0x8008B428 heap initialization','0x8008B0AC resource registration','0x8008B4B0 screen initialization'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(src.relative_to(ROOT)):sha(src),str(ld.relative_to(ROOT)):sha(ld),str(vf.relative_to(ROOT)):sha(vf)},'compile_commands':commands}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'report':str(REPORT)},indent=2))
if __name__=='__main__':main()
