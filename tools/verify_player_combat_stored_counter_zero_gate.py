"""Exhaustively verify the stored-counter zero gate in func_8004AFAC."""
import hashlib,json,struct,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_31,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME='Func8004AFACStoredCounterZeroGatePath'; START=0x8004BDA0; SELF=0x81330000; ROUTES=(0x8004BDAC,0x8004C418); REPORT=ROOT/'build/research/player-combat-stored-counter-zero-gate-verification.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m,value):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.mem_write(SELF+0x18,struct.pack('>H',value&0xffff));c.reg_write(UC_PPC_REG_31,SELF);c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,linker=load_default_tools();elf,commands=compile_cpp(zig,linker,'player_combat_paths')
 orig=PowerPCMachine(dol,{'original_path':(START,None)});cand=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf);cap={'route':None}
 def stop(c,a,s,d):
  if a in ROUTES:cap['route']=a;c.reg_write(UC_PPC_REG_PC,STOP)
 orig.cpu.hook_add(UC_HOOK_CODE,stop)
 values=range(-32768,32768)
 for value in values:
  setup(orig,value);cap['route']=None;orig.cpu.ctl_flush_tb();orig.cpu.emu_start(START,STOP,count=8);expected=cap['route']
  if expected is None:raise AssertionError((value,'no original route'))
  setup(cand,value);actual=cand.call(NAME,SELF,instruction_budget=100)
  if actual!=expected:raise AssertionError((value,hex(expected),hex(actual)))
  if value in (-32768,-1,0,1,32767) and bytes(cand.cpu.mem_read(SELF,0x400))[0x18:0x1a]!=struct.pack('>H',value&0xffff):raise AssertionError((value,'unexpected mutation'))
 src=ROOT/'research/player_combat_paths.cpp';link=ROOT/'research/player_combat_paths.ld'
 report={'status':'passed','dol_sha1':dol.sha1,'cases':65536,'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),'research/player_combat_paths.cpp':sha(src),'research/player_combat_paths.ld':sha(link),'tools/verify_player_combat_stored_counter_zero_gate.py':sha(Path(__file__))},'elf_path':'build/research/player_combat_paths.elf','elf_sha256':sha(elf),'compile_commands':commands,'scope':f'Exhaustive signed 16-bit stored-counter inputs from 0x{START:08X}, comparing routes 0x{ROUTES[0]:08X} and 0x{ROUTES[1]:08X}; unchanged state checked at signed extrema and around zero.'}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':65536,'report':str(REPORT)},indent=2))
if __name__=='__main__':main()
