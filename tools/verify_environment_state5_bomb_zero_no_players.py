"""Differentially verify state-5 timer-zero calls with an empty player list."""
import hashlib, json, random, struct, sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_17, UC_PPC_REG_18, UC_PPC_REG_19, UC_PPC_REG_23, UC_PPC_REG_24, UC_PPC_REG_30, UC_PPC_REG_31
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME, START = 'Func80031FBCState5BombZeroNoPlayers', 0x80032690
PLAY, CHANGE, TAIL = 0x80043BD0, 0x80030E64, 0x8003350C
ENV, GAME, OBJECT = 0x81300000, 0x81400000, 0x81500000
REPORT=ROOT/'build/research/environment-state5-bomb-zero-no-players-verification.json'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(machine, original, object_id, index, seed, calls):
 c=machine.cpu
 for i in range(32): c.reg_write(UC_PPC_REG_0+i,(0xCA000000|(i<<12)|seed)&0xffffffff)
 c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_LR,TAIL if original else STOP); c.reg_write(UC_PPC_REG_MSR,0x2000)
 c.mem_write(ENV,bytes(0x100)); c.mem_write(OBJECT,bytes(0x1C00)); c.mem_write(OBJECT+0x1BA5,bytes([object_id]))
 c.mem_write(0x801A5B44,struct.pack('>I',GAME)); c.mem_write(GAME+0x2D874,b'\x00')
 if original:
  for reg,val in [(UC_PPC_REG_17,0x801A0000),(UC_PPC_REG_18,0x800F0000),(UC_PPC_REG_19,0x801A0000),(UC_PPC_REG_23,ENV),(UC_PPC_REG_24,index),(UC_PPC_REG_30,0x81510000),(UC_PPC_REG_31,OBJECT)]: c.reg_write(reg,val)
  c.hook_add(UC_HOOK_CODE,lambda cpu,a,z,d:(calls.append(('play',cpu.reg_read(UC_PPC_REG_3),cpu.reg_read(UC_PPC_REG_FPR1))),cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))),begin=PLAY,end=PLAY)
  c.hook_add(UC_HOOK_CODE,lambda cpu,a,z,d:(calls.append(('change',tuple(cpu.reg_read(UC_PPC_REG_3+i) for i in range(4)))),cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))),begin=CHANGE,end=CHANGE)
  c.hook_add(UC_HOOK_CODE,lambda cpu,a,z,d:cpu.reg_write(UC_PPC_REG_PC,STOP),begin=TAIL,end=TAIL)
  entry=START
 else:
  c.hook_add(UC_HOOK_CODE,lambda cpu,a,z,d:(calls.append(('play',cpu.reg_read(UC_PPC_REG_3),cpu.reg_read(UC_PPC_REG_FPR1))),cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))),begin=PLAY,end=PLAY)
  c.hook_add(UC_HOOK_CODE,lambda cpu,a,z,d:(calls.append(('change',tuple(cpu.reg_read(UC_PPC_REG_3+i) for i in range(4)))),cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))),begin=CHANGE,end=CHANGE)
  c.reg_write(UC_PPC_REG_3,ENV); c.reg_write(UC_PPC_REG_4,index); c.reg_write(UC_PPC_REG_5,OBJECT)
  entry=machine.symbols[NAME]
 c.ctl_flush_tb(); c.emu_start(entry,STOP,count=3000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP: raise AssertionError('did not reach expected empty-player tail')
 return calls

def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol'); zig,link=load_default_tools(); elf,commands=compile_cpp(zig,link,'environment_state5_bomb_zero_no_players')
 original=PowerPCMachine(dol,{'original':(START,None)}); candidate=PowerPCMachine(dol,{NAME:(0,None)},elf=elf)
 cases=[]; rng=random.Random(0x32690)
 for oid in (0,1,6,127,255):
  for idx in (0,1,24,49): cases.append((oid,idx))
 for _ in range(64): cases.append((rng.randrange(256),rng.randrange(50)))
 for n,(oid,idx) in enumerate(cases):
  a=[]; b=[]; run(original,True,oid,idx,n,a); run(candidate,False,oid,idx,n,b)
  expected=[('play',(0x81400000+oid*0xB400+0x520)&0xffffffff,None),('change',(ENV,idx,8,0),None)]
  normalized=[(x[0],(x[1] if x[0]=='play' else x[1]),x[2] if x[0]=='play' else None) for x in a]
  if len(a)!=2 or a[0][0]!='play' or a[1][0]!='change' or a[0][1]!=expected[0][1] or a[1][1]!=expected[1][1] or b[0][0]!='play' or b[1][0]!='change' or a[0][1:]!=b[0][1:] or a[1][1:]!=b[1][1:]: raise AssertionError(f'case {n}: original={a}, candidate={b}')
 src=ROOT/'research/environment_state5_bomb_zero_no_players.cpp'; ld=ROOT/'research/environment_state5_bomb_zero_no_players.ld'; vf=Path(__file__)
 report={'status':'passed','dol_sha1':dol.sha1,'cases':len(cases),'scope':'Pristine-DOL func_80031FBC state-5 timer-zero continuation from 0x80032690 through timer-effect sound, state-8 transition, and the empty-player-list branch. Compares call order, sound ID/f1, transition arguments, and confirms zero player-count bypasses the roster scan. Nonempty player lists and downstream effects are excluded.','candidate_symbol':NAME,'isolated_dependencies':['0x80043BD0 effect sound','0x80030E64 object state transition; both intercepted at call boundary'],'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(src.relative_to(ROOT)):sha(src),str(ld.relative_to(ROOT)):sha(ld),str(vf.relative_to(ROOT)):sha(vf)},'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'compile_commands':commands}
 REPORT.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps({'status':'passed','cases':len(cases),'report':str(REPORT)},indent=2))
if __name__=='__main__': main()

