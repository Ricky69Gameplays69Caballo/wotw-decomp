"""Differentially verify event instance allocation and initialization."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BD694";START=0x800BD694;POOL=0x801FCCA0;POOL_SIZE=64*0x19c;KEYS=0x802033A0;KEY_SIZE=0x1000;SERIAL=0x80249D68;MANAGER=0x81320000;DATA=0x81321000
PROBE=0x800BE468;NO_SLOT_LOG=0x800BF4C0;INIT=0x800BD8D0
SOURCE=ROOT/"research/event_bank_loader_candidates.cpp";LINKER=ROOT/"research/event_bank_loader_candidates.ld";REPORT=ROOT/"build/research/event-bank-instance-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def be32(x):return struct.pack(">I",x&0xffffffff)
def setup(m,case):
 index,typ,actor,flags,used,serial,collisions,init_result,seed=case;c=m.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
 c.mem_write(MANAGER,bytes(rng.randrange(256) for _ in range(0x100)));c.mem_write(MANAGER+0x20,be32(DATA));c.mem_write(DATA,bytes((seed*7+i*9)&255 for i in range(0x9c*8)))
 pool=bytearray((seed*3+i*13)&255 for i in range(POOL_SIZE))
 for i in range(64):pool[i*0x19c:i*0x19c+4]=be32(0x11111111 if i<used else 0)
 c.mem_write(POOL,bytes(pool));c.mem_write(KEYS,bytes((seed*5+i*11)&255 for i in range(KEY_SIZE)));c.mem_write(SERIAL,be32(serial))
 c.reg_write(UC_PPC_REG_3,MANAGER);c.reg_write(UC_PPC_REG_4,index);c.reg_write(UC_PPC_REG_5,typ);c.reg_write(UC_PPC_REG_6,actor);c.reg_write(UC_PPC_REG_7,flags)
def run(m,original,case):
 c=m.cpu;collisions=case[6];init_result=case[7];calls=[];probes=0
 def hook(uc,a,size,data):
  nonlocal probes
  if a==PROBE:
   q=uc.reg_read(UC_PPC_REG_3);calls.append(('key-probe',q));result=1 if probes<collisions else 0;probes+=1;uc.reg_write(UC_PPC_REG_3,result);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if a==INIT:
   p=uc.reg_read(UC_PPC_REG_3);calls.append(('initialize',p));uc.reg_write(UC_PPC_REG_3,init_result);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if a==NO_SLOT_LOG:
   msg=bytes(uc.mem_read(uc.reg_read(UC_PPC_REG_3),0x80)).split(b'\0',1)[0];calls.append(('log',msg));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(START if original else m.symbols[NAME],STOP,count=200000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
 out=(tuple(calls),bytes(c.mem_read(POOL,POOL_SIZE)),bytes(c.mem_read(KEYS,KEY_SIZE)),bytes(c.mem_read(SERIAL,4)),bytes(c.mem_read(MANAGER,0x100)),bytes(c.mem_read(DATA,0x9c*8)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_3))
 c.hook_del(h);return out
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'event_bank_loader_candidates')
 old=PowerPCMachine(dol,{'original':(START,None)});new=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf)
 cases=[(0,1,0x111,0,0,0,0,1,0xBD694),(0,0,0x222,1,0,1023,3,1,0xBD695),(1,2,0x333,0,4,1022,1,0,0xBD696),(3,0xFFFFFFFF,0x444,5,0,5,2,0,0xBD697),(0,1,0x555,0,64,0,0,1,0xBD698),(2,2,0x666,0,63,0x3ff,4,1,0xBD699)]
 rng=random.Random(0xBD694)
 for i in range(72):cases.append((rng.randrange(4),rng.choice((0,1,2,0xFFFFFFFF)),rng.getrandbits(32),rng.choice((0,1,0xFFFFFFFF)),rng.choice((0,1,7,31,63,64)),rng.choice((0,1,0x3fe,0x3ff,0x400)),rng.randrange(5),rng.randrange(2),0xBD694+i+6))
 for case in cases:
  setup(old,case);setup(new,case);a=run(old,True,case);b=run(new,False,case)
  if a!=b:raise AssertionError({'case':case,'calls':(a[0],b[0]),'pool_diffs':[(i,a[1][i],b[1][i]) for i in range(POOL_SIZE) if a[1][i]!=b[1][i]][:40],'keys_equal':a[2]==b[2],'serial':(a[3],b[3]),'manager_equal':a[4]==b[4],'records_equal':a[5]==b[5],'saved':a[6]==b[6],'stack':(a[7],b[7]),'return':(a[8],b[8])})
 report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':f'Complete 572-byte event-instance constructor compared in {len(cases)} pristine-DOL cases across full/partial 64-slot pools, key collisions and serial wrap, flag variants, initializer success/failure, and varied records. Compared probe/initializer/log traces, all pool and key-table bytes, serial global, manager/record bytes, saved registers, stack, and return state. Key lookup, no-slot logging, and instance initialization boundaries were intercepted identically.','dependencies':['func_800BE468, func_800BF4C0, and func_800BD8D0 intercepted at matching boundaries'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},'compile_commands':commands}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'routine':NAME},indent=2))
if __name__=='__main__':main()
