"""Verify the signed percentage-to-counter conversion in func_8004AFAC."""
import hashlib, json, random, struct, sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, PowerPCMachine, compile_cpp, load_default_tools
NAME='Func8004AFACInitializeStoredCounterPath'; START=0x8004BD78; END=0x8004BDA0; SELF=0x81330000; REPORT=ROOT/'build/research/player-combat-stored-counter-init-verification.json'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m,val,seed):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 rng=random.Random(seed); b=bytearray(rng.getrandbits(8) for _ in range(0x400)); b[0x2ee]=val; c.mem_write(SELF,bytes(b)); c.reg_write(UC_PPC_REG_31,SELF); c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_MSR,0x2000)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol'); zig,linker=load_default_tools(); elf,commands=compile_cpp(zig,linker,'player_combat_paths')
 orig=PowerPCMachine(dol,{'original_path':(START,None)}); cand=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf); cap={'stopped':False}
 def stop(c,a,s,d):
  if a==END: cap['stopped']=True; c.reg_write(UC_PPC_REG_PC,STOP)
 orig.cpu.hook_add(UC_HOOK_CODE,stop,begin=END,end=END)
 values=list(range(256)); rng=random.Random(0xBDA0); values += [rng.randrange(256) for _ in range(128)]
 for n,val in enumerate(values):
  setup(orig,val,n); cap['stopped']=False; orig.cpu.ctl_flush_tb(); orig.cpu.emu_start(START,STOP,count=80)
  if not cap['stopped']: raise AssertionError((n,val,'did not reach end'))
  expected=bytes(orig.cpu.mem_read(SELF,0x400))
  setup(cand,val,n); actual_route=cand.call(NAME,SELF); actual=bytes(cand.cpu.mem_read(SELF,0x400))
  if actual_route!=END or actual!=expected: raise AssertionError((n,val,hex(actual_route),struct.unpack('>h',expected[0x18:0x1a]),struct.unpack('>h',actual[0x18:0x1a])))
 src=ROOT/'research/player_combat_paths.cpp'; link=ROOT/'research/player_combat_paths.ld'
 report={'status':'passed','dol_sha1':dol.sha1,'cases':len(values),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),'research/player_combat_paths.cpp':sha(src),'research/player_combat_paths.ld':sha(link),'tools/verify_player_combat_stored_counter_init.py':sha(Path(__file__))},'elf_path':'build/research/player_combat_paths.elf','elf_sha256':sha(elf),'compile_commands':commands,'scope':f'{len(values)} pristine-DOL cases from 0x{START:08X} through boundary 0x{END:08X}; covers all 256 values of the source byte at instance+0x2EE.'}
 REPORT.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps({'status':'passed','cases':len(values),'report':str(REPORT)},indent=2))
if __name__=='__main__':main()
