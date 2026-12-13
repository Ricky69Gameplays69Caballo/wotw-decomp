"""Verify the frontend callback argument-state capture routine."""
import hashlib,json,random,struct,sys
from pathlib import Path
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_14,UC_PPC_REG_31,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT,STACK,STOP,PowerPCMachine,compile_cpp,load_default_tools
NAME='func_800BBEE4';START=0x800BBEE4;GLOBALS=0x801F9328;WINDOW=0x20;REPORT=ROOT/'build/research/frontend-register-helpers-verification.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m,n,args):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 rng=random.Random(0xBBEE+n);win=bytes(rng.getrandbits(8) for _ in range(WINDOW));c.mem_write(GLOBALS,win)
 for reg in range(14,32):c.reg_write(UC_PPC_REG_0+reg,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 for i,value in enumerate(args):c.reg_write(UC_PPC_REG_3+i,value&0xffffffff)
def snapshot(m):
 c=m.cpu;return (bytes(c.mem_read(GLOBALS,WINDOW)),[c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)],c.reg_read(UC_PPC_REG_1))
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,linker=load_default_tools();elf,commands=compile_cpp(zig,linker,'frontend_register_helpers')
 orig=PowerPCMachine(dol,{'original_path':(START,None)});cand=PowerPCMachine(dol,{NAME:(0,None)},elf=elf)
 rng=random.Random(0x932C);cases=[[rng.getrandbits(32) for _ in range(5)] for _ in range(1024)]
 cases.extend([[0,0,0,0,0],[0xffffffff,0x80000000,0x7fffffff,0x12345678,0xa5a5a5a5]])
 for n,args in enumerate(cases):
  setup(orig,n,args);orig.cpu.ctl_flush_tb();orig.cpu.emu_start(START,STOP,count=100);expected=snapshot(orig)
  if orig.cpu.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError((n,'original did not return'))
  setup(cand,n,args);cand.cpu.emu_start(cand.symbols[NAME],STOP,count=100)
  if cand.cpu.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError((n,'candidate did not return'))
  actual=snapshot(cand)
  if actual!=expected:raise AssertionError((n,args,expected,actual))
 src=ROOT/'research/frontend_register_helpers.cpp';link=ROOT/'research/frontend_register_helpers.ld'
 report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),'research/frontend_register_helpers.cpp':sha(src),'research/frontend_register_helpers.ld':sha(link),'tools/verify_frontend_register_helpers.py':sha(Path(__file__))},'elf_path':'build/research/frontend_register_helpers.elf','elf_sha256':sha(elf),'compile_commands':commands,'scope':f'{len(cases)} full-routine pristine-DOL calls to 0x{START:08X}; compares the five global stores, surrounding global bytes, preserved r14-r31, and restored stack.'}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','calls':len(cases),'report':str(REPORT)},indent=2))
if __name__=='__main__':main()
