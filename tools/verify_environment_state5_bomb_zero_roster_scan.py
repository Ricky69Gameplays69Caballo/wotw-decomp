"""Differentially verify the state-5 timer-zero player roster scan."""
import hashlib, json, random, struct, sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_FPR1, UC_PPC_REG_FPR2, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_17, UC_PPC_REG_18, UC_PPC_REG_19, UC_PPC_REG_23, UC_PPC_REG_24, UC_PPC_REG_30, UC_PPC_REG_31
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME, START = 'Func80031FBCState5BombZeroRosterScan', 0x80032690
PLAY, CHANGE, SPAWN_PLAYER, TAIL = 0x80043BD0, 0x80030E64, 0x8003BEC4, 0x8003350C
ENV, GAME, OBJECT, FX = 0x81300000, 0x81400000, 0x81500000, 0x81510000
REPORT=ROOT/'build/research/environment-state5-bomb-zero-roster-scan-verification.json'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(machine, original, object_id, index, count, active, seed):
 c=machine.cpu; traces=[]
 for i in range(32): c.reg_write(UC_PPC_REG_0+i,(0xD2000000|(i<<12)|seed)&0xffffffff)
 c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_LR,TAIL if original else STOP); c.reg_write(UC_PPC_REG_MSR,0x2000)
 c.mem_write(ENV,bytes(0x100)); c.mem_write(OBJECT,bytes(0x1C00)); c.mem_write(OBJECT+0x1BA5,bytes([object_id]))
 c.mem_write(0x801A5B44,struct.pack('>I',GAME)); c.mem_write(GAME+0x2D874,bytes([count]))
 for i in range(count):
  base=GAME+0x520+i*0xB400
  c.mem_write(base+0xB388,struct.pack('>I',0x81410000+i if i in active else 0))
 def hook(tag):
  def cb(cpu,address,size,data):
   regs=1 if tag=='play' else (4 if tag=='change' else 5)
   traces.append((tag,tuple(cpu.reg_read(UC_PPC_REG_3+i) for i in range(regs)),cpu.reg_read(UC_PPC_REG_FPR1) if tag!='change' else None,cpu.reg_read(UC_PPC_REG_FPR2) if tag=='spawn' else None))
   cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))
  return cb
 c.hook_add(UC_HOOK_CODE,hook('play'),begin=PLAY,end=PLAY)
 c.hook_add(UC_HOOK_CODE,hook('change'),begin=CHANGE,end=CHANGE)
 c.hook_add(UC_HOOK_CODE,hook('spawn'),begin=SPAWN_PLAYER,end=SPAWN_PLAYER)
 if original:
  for reg,val in [(UC_PPC_REG_17,0x801A0000),(UC_PPC_REG_18,0x800F0000),(UC_PPC_REG_19,0x801A0000),(UC_PPC_REG_23,ENV),(UC_PPC_REG_24,index),(UC_PPC_REG_30,FX),(UC_PPC_REG_31,OBJECT)]: c.reg_write(reg,val)
  c.hook_add(UC_HOOK_CODE,lambda cpu,a,z,d:cpu.reg_write(UC_PPC_REG_PC,STOP),begin=TAIL,end=TAIL)
  entry=START
 else:
  c.reg_write(UC_PPC_REG_3,ENV); c.reg_write(UC_PPC_REG_4,index); c.reg_write(UC_PPC_REG_5,OBJECT); c.reg_write(UC_PPC_REG_6,FX)
  entry=machine.symbols[NAME]
 c.ctl_flush_tb(); c.emu_start(entry,STOP,count=5000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP: raise AssertionError(f'case did not reach completion: PC={c.reg_read(UC_PPC_REG_PC):#x}')
 return traces

def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol'); zig,link=load_default_tools(); elf,commands=compile_cpp(zig,link,'environment_state5_bomb_zero_roster_scan')
 original=PowerPCMachine(dol,{'original':(START,None)}); candidate=PowerPCMachine(dol,{NAME:(0,None)},elf=elf)
 cases=[]; rng=random.Random(0x32748)
 for count in range(5):
  for oid in (0,1,3,255):
   for active in (set(),set(range(count))): cases.append((oid,rng.randrange(50),count,active))
 for _ in range(96):
  count=rng.randrange(5); active={i for i in range(count) if rng.randrange(2)}
  cases.append((rng.randrange(256),rng.randrange(50),count,active))
 for n,(oid,index,count,active) in enumerate(cases):
  a=run(original,True,oid,index,count,active,n); b=run(candidate,False,oid,index,count,active,n)
  if a!=b: raise AssertionError(f'case {n}: original={a}, candidate={b}')
 src=ROOT/'research/environment_state5_bomb_zero_roster_scan.cpp'; ld=ROOT/'research/environment_state5_bomb_zero_roster_scan.ld'; vf=Path(__file__)
 report={'status':'passed','dol_sha1':dol.sha1,'cases':len(cases),'scope':'Pristine-DOL func_80031FBC state-5 timer-zero continuation from 0x80032690 through the full roster loop and common-tail join, with player counts 0-4. Verifies effect-sound and object-state call order, each eligible per-player effect call, owner-slot skip, zero/nonzero player effect records, integer registers, and f1/f2. Effect/audio/state services are intercepted; service internals and roster counts above four are excluded.','candidate_symbol':NAME,'isolated_dependencies':['0x80043BD0 effect sound','0x80030E64 state-8 transition','0x8003BEC4 per-player effect dispatch'],'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(src.relative_to(ROOT)):sha(src),str(ld.relative_to(ROOT)):sha(ld),str(vf.relative_to(ROOT)):sha(vf)},'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'compile_commands':commands}
 REPORT.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps({'status':'passed','cases':len(cases),'report':str(REPORT)},indent=2))
if __name__=='__main__': main()



