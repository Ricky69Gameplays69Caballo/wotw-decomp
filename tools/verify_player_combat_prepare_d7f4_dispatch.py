"""Verify register setup before func_8004AFAC dispatches func_8004D7F4."""
import hashlib,json,random,struct,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_31,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME='Func8004AFACPrepareD7F4DispatchPath';START=0x8004BDAC;CALL=0x8004C2CC;SELF=0x81330000;INPUT=0x81E10000;OUTPUT=0x81E11000;REPORT=ROOT/'build/research/player-combat-prepare-d7f4-dispatch-verification.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,linker=load_default_tools();elf,commands=compile_cpp(zig,linker,'player_combat_paths')
 orig=PowerPCMachine(dol,{'original_path':(START,None)});cand=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf);capture={'args':None}
 def helper(c,a,s,d):
  capture['args']=[c.reg_read(UC_PPC_REG_3+i) for i in range(8)];c.reg_write(UC_PPC_REG_PC,STOP)
 orig.cpu.hook_add(UC_HOOK_CODE,helper,begin=CALL,end=CALL)
 rng=random.Random(0xC2CC);cases=[]
 for n in range(1024):
  regs=[rng.getrandbits(32) for _ in range(32)];regs[31]=SELF;regs[1]=STACK;regs[3]=SELF;regs[9]=rng.getrandbits(32);regs[10]=rng.getrandbits(32);cases.append(regs)
 cases.extend([[0]*32 for _ in range(1)])
 for n,regs in enumerate(cases):
  regs[31]=SELF;regs[1]=STACK;orig.cpu.mem_write(SELF,bytes((i*31+n)&255 for i in range(0x400)))
  for i,val in enumerate(regs):orig.cpu.reg_write(UC_PPC_REG_0+i,val&0xffffffff)
  orig.cpu.reg_write(UC_PPC_REG_LR,STOP);orig.cpu.reg_write(UC_PPC_REG_MSR,0x2000);capture['args']=None;orig.cpu.ctl_flush_tb();orig.cpu.emu_start(START,STOP,count=20)
  expected=capture['args']
  if expected is None:raise AssertionError((n,'helper not reached'))
  cand.cpu.mem_write(INPUT,struct.pack('>32I',*(v&0xffffffff for v in regs)));cand.cpu.mem_write(OUTPUT,bytes(32))
  route=cand.call(NAME,INPUT,OUTPUT);actual=list(struct.unpack('>8I',cand.cpu.mem_read(OUTPUT,32)))
  if route!=CALL or actual!=expected:raise AssertionError((n,hex(route),expected,actual))
 src=ROOT/'research/player_combat_paths.cpp';link=ROOT/'research/player_combat_paths.ld'
 report={'status':'passed','dol_sha1':dol.sha1,'cases':len(cases),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),'research/player_combat_paths.cpp':sha(src),'research/player_combat_paths.ld':sha(link),'tools/verify_player_combat_prepare_d7f4_dispatch.py':sha(Path(__file__))},'elf_path':'build/research/player_combat_paths.elf','elf_sha256':sha(elf),'compile_commands':commands,'scope':f'{len(cases)} pristine-DOL GPR-state cases from 0x{START:08X} to internal continuation 0x{CALL:08X}; compares live r3-r10.'}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'report':str(REPORT)},indent=2))
if __name__=='__main__':main()
