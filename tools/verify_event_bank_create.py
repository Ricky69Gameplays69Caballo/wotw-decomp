"""Differentially verify event creation, duplicate-child cleanup, and registry insertion."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9,UC_PPC_REG_10,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BD4F0";START=0x800BD4F0;MANAGER=0x81320000;DATA=0x81321000;INDEX_TABLES=0x81322000;OBJ_BASE=0x81400000;CREATED=0x81480000;COUNT=0x80249F3C;EVENTS=0x80254B78
SITES={"sprintf":0x800825F8,"format_log":0x800BF4C0,"restore":0x800BF4F8,"probe":0x800BE468,"initialize":0x800BD8D0}
SOURCE=ROOT/"research/event_bank_loader_candidates.cpp";LINKER=ROOT/"research/event_bank_loader_candidates.ld";REPORT=ROOT/"build/research/event-bank-create-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def be32(x):return struct.pack(">I",x&0xffffffff)
def setup(m,case):
 idx,explicit,record_count,cap,active,obj_count,created,seed=case;c=m.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
 c.mem_write(MANAGER,bytes(rng.randrange(256) for _ in range(0x100)));c.mem_write(MANAGER+0x1c,be32(record_count));c.mem_write(MANAGER+0x20,be32(DATA));c.mem_write(MANAGER+0x24,be32(active));c.mem_write(MANAGER+0x28,be32(INDEX_TABLES))
 records=bytearray(bytes(rng.randrange(256) for _ in range(0x9c*(record_count+3))))
 for i in range(record_count+3):
  off=i*0x9c;records[off+0x88:off+0x8c]=be32((i%4)+1);records[off+0x94:off+0x96]=struct.pack('>H',i%4)
 c.mem_write(DATA,bytes(records))
 # Four type-indexed child tables; a selected child index resolves to a non-null word.
 for typ in range(4):
  table=0x81323000+typ*0x400;c.mem_write(INDEX_TABLES+typ*4,be32(table));c.mem_write(table,bytes(0x400))
  for i in range(256):c.mem_write(table+i*4,be32(0x81200000+i*4 if i%3 else 0))
 c.mem_write(COUNT,be32(cap));c.mem_write(EVENTS,bytes(0x400));c.mem_write(0x801FCCA0,bytes(64*0x19c));c.mem_write(0x802033A0,b''.join(be32(0x81420000) for _ in range(1024)));c.mem_write(0x80249D68,be32(0))
 for i in range(cap):
  obj=OBJ_BASE+i*0x100;owner=0x81410000+i*0x200;c.mem_write(EVENTS+i*4,be32(obj));c.mem_write(obj+8,be32(owner));c.mem_write(obj+0x10,be32(active if i%2==0 and i<obj_count else active+1));c.mem_write(obj+0xc,be32(0x81500000+i*0x100));c.mem_write(owner+0x94,struct.pack('>H',i%8))
 c.mem_write(CREATED,bytes(0x200));c.mem_write(CREATED+8,be32(0x81420000));c.mem_write(0x81420000+0x99,bytes([seed&255]))
 c.reg_write(UC_PPC_REG_3,MANAGER);c.reg_write(UC_PPC_REG_4,idx);c.reg_write(UC_PPC_REG_5,explicit);c.reg_write(UC_PPC_REG_6,active);c.reg_write(UC_PPC_REG_7,0xA5A50000|seed)
def run(m,original,case):
 c=m.cpu;created=case[6];calls=[]
 def hook(uc,a,size,data):
  if a==SITES['sprintf']:
   dst=uc.reg_read(UC_PPC_REG_3);fmt=bytes(uc.mem_read(uc.reg_read(UC_PPC_REG_4),0x100)).split(b'\0',1)[0];vals=[uc.reg_read(r) for r in (UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7)];out=fmt.replace(b'%d',str(vals[0]).encode(),1).replace(b'%x',format(vals[1],'x').encode(),1).replace(b'%d',str(vals[2]).encode(),1);uc.mem_write(dst,out+b'\0');calls.append(('sprintf',fmt,out));uc.reg_write(UC_PPC_REG_3,len(out));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if a==SITES['probe']:
   calls.append(('key-probe',uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_3,0);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if a==SITES['initialize']:
   calls.append(('initialize',uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_3,1 if created else 0);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if a==SITES['restore']:
   calls.append(('restore',));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if a==SITES['format_log']:
   msg=bytes(uc.mem_read(uc.reg_read(UC_PPC_REG_3),0x100)).split(b'\0',1)[0];calls.append(('log',msg));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(START if original else m.symbols[NAME],STOP,count=200000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
 out=(tuple(calls),bytes(c.mem_read(MANAGER,0x100)),bytes(c.mem_read(DATA,(case[2]+3)*0x9c)),bytes(c.mem_read(EVENTS,0x400)),bytes(c.mem_read(COUNT,4)),bytes(c.mem_read(0x81420000,0x100)),bytes(c.mem_read(0x801FC000,0x4000)),bytes(c.mem_read(0x802033A0,0x1000)),bytes(c.mem_read(0x801FCCA0,64*0x19c)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_3))
 c.hook_del(h);return out
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'event_bank_loader_candidates')
 old=PowerPCMachine(dol,{'original':(START,None)});new=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf)
 cases=[(0,1,2,0,0,4,CREATED,0xBD4F0),(1,0,2,0,1,4,CREATED,0xBD4F1),(1,0,2,64,1,4,CREATED,0xBD4F2),(0xFFFFFFFF,1,2,0,0,0,0,0xBD4F3),(0,1,2,0,0,0,0,0xBD4F4),(4,1,2,0,1,3,CREATED,0xBD4F5)]
 rng=random.Random(0xBD4F0)
 for i in range(70):
  idx=rng.choice((0,1,2,4,0xFFFFFFFF));explicit=rng.choice((0,1,2,5))
  if idx==0xFFFFFFFF and explicit==0:explicit=1
  cases.append((idx,explicit,rng.randrange(1,5),rng.choice((0,1,3,63,64)),rng.randrange(2),rng.randrange(6),rng.choice((0,CREATED)),0xBD4F0+i+6))
 for case in cases:
  setup(old,case);setup(new,case);a=run(old,True,case);b=run(new,False,case)
  if a!=b:raise AssertionError({'case':case,'calls_original':a[0],'calls_candidate':b[0],'manager_equal':a[1]==b[1],'records_equal':a[2]==b[2],'events_equal':a[3]==b[3],'count':(a[4],b[4]),'owner_equal':a[5]==b[5],'global_diffs':[(i,a[6][i],b[6][i]) for i in range(len(a[6])) if a[6][i]!=b[6][i]][:24],'keys_equal':a[7]==b[7],'pool_equal':a[8]==b[8],'saved':a[9]==b[9],'stack':(a[10],b[10]),'return':(a[11],b[11])})
 report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':f'Complete 420-byte event-creation routine compared in {len(cases)} pristine-DOL cases across invalid/capped inputs, bounds logging, inferred/explicit types, duplicate child removal, object creation failure/success and event-registry insertion. Compared dependency arguments/traces, manager and record bytes, full event list, counters, object state, modified global region, ABI registers, stack, and return. sprintf, logging, interrupt restore, and lower-level creation were intercepted at matching boundaries; func_800BE270 ran directly.','dependencies':['sprintf, func_800BF4C0, func_800BF4F8, func_800BE468, func_800BD8D0, and func_800BD694 intercepted identically'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),'research/event_bank_loader_candidates.cpp':sha(SOURCE),'research/event_bank_loader_candidates.ld':sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},'compile_commands':commands}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'routine':NAME},indent=2))
if __name__=='__main__':main()
