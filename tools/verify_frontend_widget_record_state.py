"""Verify one callback-record update pass inside func_800CECA8."""
import hashlib,json,random,struct,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_31,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT,STACK,STOP,PowerPCMachine,compile_cpp,load_default_tools
NAME='FrontendWidgetRecordStatePath';START=0x800CECDC;END=0x800CEDEC;SELF=0x81330000;TABLE=0x8018E3D0;OUT=0x81E11000;REPORT=ROOT/'build/research/frontend-widget-record-state-verification.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m,n,flags,value):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 rng=random.Random(0xCECDC+n);b=bytearray(rng.getrandbits(8) for _ in range(0x80));b[0:4]=struct.pack('>I',0x80123450+n*4);b[4:8]=struct.pack('>I',flags&0xffffffff);b[8:12]=struct.pack('>i',value);c.mem_write(SELF,bytes(b));c.mem_write(OUT,bytes(8));c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_3,0x10000);c.reg_write(UC_PPC_REG_4,SELF);c.reg_write(UC_PPC_REG_31,TABLE);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,linker=load_default_tools();elf,commands=compile_cpp(zig,linker,'frontend_record_paths')
 orig=PowerPCMachine(dol,{'original_path':(START,None)});cand=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf);cap={'end':False,'flags':None}
 def stop(c,a,s,d):
  if a==END:cap.update(end=True,flags=(c.reg_read(UC_PPC_REG_7),c.reg_read(UC_PPC_REG_6)));c.reg_write(UC_PPC_REG_PC,STOP)
 orig.cpu.hook_add(UC_HOOK_CODE,stop,begin=END,end=END)
 relevant=(0x20000000,0x10000000,0x4,0x80000000);cases=[]
 for bits in range(16):
  flags=sum(bit for i,bit in enumerate(relevant) if bits&(1<<i))
  vals=range(60) if (flags&0x10000000 and not flags&4) else (0,1,59,-905,-904,60,61)
  for value in vals:cases.append((flags,value))
 rng=random.Random(0xCEDEC)
 for _ in range(1024):
  flags=rng.getrandbits(32);value=rng.choice(tuple(range(60))+(-905,-904,60,61));cases.append((flags,value))
 for n,(flags,value) in enumerate(cases):
  setup(orig,n,flags,value);cap.update(end=False,flags=None);orig.cpu.ctl_flush_tb();orig.cpu.emu_start(START,STOP,count=160)
  if not cap['end']:raise AssertionError((n,hex(flags),value,'original did not reach boundary'))
  expected=(bytes(orig.cpu.mem_read(SELF,0x80)),cap['flags'])
  setup(cand,n,flags,value);route=cand.call(NAME,SELF,TABLE,0x10000,OUT);actual=(bytes(cand.cpu.mem_read(SELF,0x80)),tuple(struct.unpack('>2I',cand.cpu.mem_read(OUT,8))))
  if route!=END or actual!=expected:
   diffs=[(i,a,b) for i,(a,b) in enumerate(zip(expected[0],actual[0])) if a!=b]
   raise AssertionError((n,hex(flags),value,hex(route),diffs[:8],expected[1],actual[1]))
 src=ROOT/'research/frontend_record_paths.cpp';link=ROOT/'research/frontend_record_paths.ld'
 report={'status':'passed','dol_sha1':dol.sha1,'cases':len(cases),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),'research/frontend_record_paths.cpp':sha(src),'research/frontend_record_paths.ld':sha(link),'tools/verify_frontend_widget_record_state.py':sha(Path(__file__))},'elf_path':'build/research/frontend_record_paths.elf','elf_sha256':sha(elf),'compile_commands':commands,'scope':f'{len(cases)} pristine-DOL cases from 0x{START:08X} through boundary 0x{END:08X}; exercises the three record flags, every valid lookup-table index 0-59, threshold values, and randomized flags/state.'}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'report':str(REPORT)},indent=2))
if __name__=='__main__':main()
