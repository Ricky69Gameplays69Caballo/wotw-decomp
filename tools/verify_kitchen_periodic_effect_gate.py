"""Verify CKitchenSE's periodic-effects counter and branch gate."""
import hashlib,json,random,struct,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_3,UC_PPC_REG_31,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT,STOP,PowerPCMachine,compile_cpp,load_default_tools
NAME='ProcessKitchenPeriodicEffectGatePath';START=0x8006EFBC;ROUTES=(0x8006F00C,0x8006F040);SELF=0x81330000;REPORT=ROOT/'build/research/kitchen-periodic-effect-gate-verification.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m,n,phase,timer,loop_result):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 rng=random.Random(0xEFBC+n);b=bytearray(rng.getrandbits(8) for _ in range(0x200));b[0xD0]=phase;b[0xD8:0xDA]=struct.pack('>H',timer);c.mem_write(SELF,bytes(b));c.reg_write(UC_PPC_REG_3,loop_result&0xffffffff);c.reg_write(UC_PPC_REG_31,SELF);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,linker=load_default_tools();elf,commands=compile_cpp(zig,linker,'kitchen_event_paths')
 orig=PowerPCMachine(dol,{'original_path':(START,None)});cand=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf);cap={'route':None}
 def stop(c,a,s,d):
  if a in ROUTES:cap['route']=a;c.reg_write(UC_PPC_REG_PC,STOP)
 orig.cpu.hook_add(UC_HOOK_CODE,stop)
 cases=[]
 for phase in range(256):
  for timer in (0,1,0x7fff,0xffd0,0xffff):
   for loop_result in (0,1,255,256,0xffffffff):cases.append((phase,timer,loop_result))
 rng=random.Random(0xF040)
 for _ in range(512):cases.append((rng.randrange(256),rng.randrange(65536),rng.getrandbits(32)))
 for n,(phase,timer,loop_result) in enumerate(cases):
  setup(orig,n,phase,timer,loop_result);cap['route']=None;orig.cpu.ctl_flush_tb();orig.cpu.emu_start(START,STOP,count=40);expected_route=cap['route']
  if expected_route is None:raise AssertionError((n,'original route missing'))
  expected=bytes(orig.cpu.mem_read(SELF,0x200));setup(cand,n,phase,timer,loop_result);actual_route=cand.call(NAME,SELF,loop_result);actual=bytes(cand.cpu.mem_read(SELF,0x200))
  if actual_route!=expected_route or actual!=expected:raise AssertionError((n,(phase,timer,loop_result),hex(expected_route),hex(actual_route),expected[0xD0:0xDA].hex(),actual[0xD0:0xDA].hex()))
 src=ROOT/'research/kitchen_event_paths.cpp';link=ROOT/'research/kitchen_event_paths.ld'
 report={'status':'passed','dol_sha1':dol.sha1,'cases':len(cases),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),'research/kitchen_event_paths.cpp':sha(src),'research/kitchen_event_paths.ld':sha(link),'tools/verify_kitchen_periodic_effect_gate.py':sha(Path(__file__))},'elf_path':'build/research/kitchen_event_paths.elf','elf_sha256':sha(elf),'compile_commands':commands,'scope':f'{len(cases)} pristine-DOL cases from 0x{START:08X} through periodic-effect route at 0x{ROUTES[0]:08X} or next interval at 0x{ROUTES[1]:08X}; all phase bytes, wrap values, and return-byte values are covered.'}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'report':str(REPORT)},indent=2))
if __name__=='__main__':main()
