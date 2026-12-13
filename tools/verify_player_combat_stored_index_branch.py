"""Differentially verify the stored-target index branch in func_8004AFAC."""
import hashlib, json, random, struct, sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools
NAME='Func8004AFACStoredIndexBranchPath'; START=0x8004BD20; TARGET=0x81330000; REPORT=ROOT/'build/research/player-combat-stored-index-branch-verification.json'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m, index, seed):
 c=m.cpu
 for i in range(32): c.reg_write(UC_PPC_REG_0+i,0)
 rng=random.Random(seed); body=bytes(rng.getrandbits(8) for _ in range(0x400)); body=body[:8]+struct.pack('>I',index&0xffffffff)+body[12:]
 c.mem_write(TARGET,body); c.reg_write(UC_PPC_REG_31,TARGET); c.reg_write(UC_PPC_REG_1,STACK-0x100); c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_MSR,0x2000)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol'); zig,linker=load_default_tools(); elf,commands=compile_cpp(zig,linker,'player_combat_paths')
 orig=PowerPCMachine(dol,{'original_path':(START,None)}); cand=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf); cap={'route':None}
 def stop(c,a,s,d):
  if a in (0x8004BD2C,0x8004C418): cap['route']=a; c.reg_write(UC_PPC_REG_PC,STOP)
 orig.cpu.hook_add(UC_HOOK_CODE,stop)
 values=[-1,0,1,2,7,0x1234,0x7fffffff,-2,-128,127]+[random.Random(i).randrange(-2**31,2**31) for i in range(246)]
 for n,index in enumerate(values):
  setup(orig,index,n); cap['route']=None; orig.cpu.ctl_flush_tb(); orig.cpu.emu_start(START,STOP,count=40)
  route=cap['route']
  if route is None: raise AssertionError((n,index,'no original route'))
  expected=bytes(orig.cpu.mem_read(TARGET,0x400))
  setup(cand,index,n); actual=cand.call(NAME,TARGET)
  body=bytes(cand.cpu.mem_read(TARGET,0x400))
  if (route,expected)!=(actual,body): raise AssertionError((n,index,hex(route),hex(actual)))
 source=ROOT/'research/player_combat_paths.cpp'; link=ROOT/'research/player_combat_paths.ld'
 report={'status':'passed','dol_sha1':dol.sha1,'cases':len(values),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),'research/player_combat_paths.cpp':sha(source),'research/player_combat_paths.ld':sha(link),'tools/verify_player_combat_stored_index_branch.py':sha(Path(__file__))},'elf_path':'build/research/player_combat_paths.elf','elf_sha256':sha(elf),'compile_commands':commands,'scope':f'{len(values)} pristine-DOL cases from 0x{START:08X} to routes at 0x8004BD2C or 0x8004C418; signed stored indices include -1 and randomized 32-bit values.'}
 REPORT.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps({'status':'passed','cases':len(values),'report':str(REPORT)},indent=2))
if __name__=='__main__': main()
