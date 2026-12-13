"""Differentially verify CKitchenSE's water animation state update."""
import hashlib,json,random,struct,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_31,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME='ProcessKitchenWaterAnimationPath';START=0x8006EDB4;END=0x8006EE38;SELF=0x81330000;REPORT=ROOT/'build/research/kitchen-water-animation-path-verification.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m,n,phase,frame,reverse):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 rng=random.Random(0xEDB4+n);body=bytearray(rng.getrandbits(8) for _ in range(0x200));body[0xD1]=phase;body[0xC8:0xCA]=struct.pack('>H',frame);body[0xCC:0xD0]=struct.pack('>I',reverse);c.mem_write(SELF,bytes(body));c.reg_write(UC_PPC_REG_31,SELF);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,linker=load_default_tools();elf,commands=compile_cpp(zig,linker,'kitchen_event_paths')
 orig=PowerPCMachine(dol,{'original_path':(START,None)});cand=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf);cap={'end':False}
 def stop(c,a,s,d):
  if a==END:cap['end']=True;c.reg_write(UC_PPC_REG_PC,STOP)
 orig.cpu.hook_add(UC_HOOK_CODE,stop,begin=END,end=END)
 cases=[]
 for phase in range(256):
  for frame in (0,1,2,6,7,8,9,255,256,32767,65534,65535):
   for reverse in (0,1,2,0xffffffff):cases.append((phase,frame,reverse))
 rng=random.Random(0x6EE38)
 for _ in range(1024):cases.append((rng.randrange(256),rng.randrange(65536),rng.choice((0,1,2,0xffffffff))))
 for n,(phase,frame,reverse) in enumerate(cases):
  setup(orig,n,phase,frame,reverse);cap['end']=False;orig.cpu.ctl_flush_tb();orig.cpu.emu_start(START,STOP,count=100)
  if not cap['end']:raise AssertionError((n,'original did not reach boundary'))
  expected=bytes(orig.cpu.mem_read(SELF,0x200))
  setup(cand,n,phase,frame,reverse);route=cand.call(NAME,SELF);actual=bytes(cand.cpu.mem_read(SELF,0x200))
  if route!=END or actual!=expected:raise AssertionError((n,(phase,frame,reverse),hex(route),expected[0xC8:0xD2].hex(),actual[0xC8:0xD2].hex()))
 src=ROOT/'research/kitchen_event_paths.cpp';link=ROOT/'research/kitchen_event_paths.ld'
 report={'status':'passed','dol_sha1':dol.sha1,'cases':len(cases),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),'research/kitchen_event_paths.cpp':sha(src),'research/kitchen_event_paths.ld':sha(link),'tools/verify_kitchen_water_animation_path.py':sha(Path(__file__))},'elf_path':'build/research/kitchen_event_paths.elf','elf_sha256':sha(elf),'compile_commands':commands,'scope':f'{len(cases)} pristine-DOL cases from 0x{START:08X} through 0x{END:08X}; covers every phase byte, boundary counter values, and direction flags including noncanonical nonzero values.'}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'report':str(REPORT)},indent=2))
if __name__=='__main__':main()
