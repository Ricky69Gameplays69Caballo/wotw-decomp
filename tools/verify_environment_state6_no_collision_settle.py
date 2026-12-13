"""Verify the no-collision state-6 settle branch through the common join."""
import hashlib,json,random,struct,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_9,UC_PPC_REG_FPR1,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_15,UC_PPC_REG_16,UC_PPC_REG_22,UC_PPC_REG_23,UC_PPC_REG_24,UC_PPC_REG_30,UC_PPC_REG_31
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME,START,CHANGE,TAIL='Func80031FBCState6NoCollisionSettle',0x80032A14,0x80030E64,0x8003350C
ENV,OBJ,SUB=0x81300000,0x81400000,0x81500000
INTERVAL=0x800FC960
REPORT=ROOT/'build/research/environment-state6-no-collision-settle-verification.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(machine,original,case):
 timer,count,substate,y,interval,index=case;c=machine.cpu;calls=[]
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,(0xEF000000|(i<<12)|count)&0xffffffff)
 for i in range(32):c.reg_write(UC_PPC_REG_FPR1+i,0x3FF0000000000000+i)
 c.reg_write(UC_PPC_REG_1,STACK-0xF8 if original else STACK);c.reg_write(UC_PPC_REG_LR,TAIL if original else STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 obj=bytearray(0x1C00);obj[0x1B94:0x1B98]=struct.pack('>I',SUB);obj[0x1B64:0x1B68]=struct.pack('>f',timer);obj[0x1BA0:0x1BA4]=struct.pack('>I',count);obj[0x1BA4]=6;obj[0x1BAD]=17
 obj[0x1B60:0x1B6C]=struct.pack('>3f',1.25,timer,-3.5);obj[0x1B6C:0x1B78]=struct.pack('>3f',5.0,y,-7.0);c.mem_write(OBJ,bytes(obj))
 sub=bytearray(0x100);sub[0x7B]=substate;c.mem_write(SUB,bytes(sub));c.mem_write(INTERVAL,struct.pack('>I',interval))
 if original:
  c.reg_write(UC_PPC_REG_3,0)
  for reg,val in ((UC_PPC_REG_15,0),(UC_PPC_REG_16,0x80100000),(UC_PPC_REG_22,0),(UC_PPC_REG_23,ENV),(UC_PPC_REG_24,index),(UC_PPC_REG_31,OBJ)):c.reg_write(reg,val)
  c.reg_write(UC_PPC_REG_FPR1+26,0x4018000000000000);c.reg_write(UC_PPC_REG_FPR1+29,0)
  c.hook_add(UC_HOOK_CODE,lambda cpu,a,z,d:(calls.append(tuple(cpu.reg_read(UC_PPC_REG_3+i) for i in range(4))),cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))),begin=CHANGE,end=CHANGE)
  c.hook_add(UC_HOOK_CODE,lambda cpu,a,z,d:cpu.reg_write(UC_PPC_REG_PC,STOP),begin=TAIL,end=TAIL);entry=START
 else:
  c.reg_write(UC_PPC_REG_3,ENV);c.reg_write(UC_PPC_REG_4,index);c.reg_write(UC_PPC_REG_5,OBJ);c.hook_add(UC_HOOK_CODE,lambda cpu,a,z,d:(calls.append(tuple(cpu.reg_read(UC_PPC_REG_3+i) for i in range(4))),cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))),begin=CHANGE,end=CHANGE);entry=machine.symbols[NAME]
 c.ctl_flush_tb()
 try:c.emu_start(entry,STOP,count=8000)
 except Exception as exc:raise RuntimeError(f'emulation fault at PC={c.reg_read(UC_PPC_REG_PC):#x}, r1={c.reg_read(UC_PPC_REG_1):#x}, case={case}') from exc
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(f'path did not reach expected stop: {c.reg_read(UC_PPC_REG_PC):#x}')
 return bytes(c.mem_read(OBJ,0x1C00)),calls

def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'environment_state6_no_collision_settle')
 original=PowerPCMachine(dol,{'original':(START,None)});candidate=PowerPCMachine(dol,{NAME:(0,None)},elf=elf)
 cases=[];rng=random.Random(0x32A14)
 for timer in (0.0,0.0001,-0.0001,0.0002,-0.0002,0.01,-0.01,2.0,-2.0):
  for count in (0,1,10,25,30):
   for substate in (0,5,9,10,255):
    for y in (-103.0,-102.0,-101.0,-100.0,-99.0):cases.append((timer,count,substate,y,128,rng.randrange(50)))
 for y in (-103.0,-100.0,-99.0):
  for index in (0,17,49):cases.append((0.5,0,8,y,128,index))
 for _ in range(128):
  interval=rng.choice((64,128,256,1024));count=rng.randrange(0,interval//2-1)
  cases.append((rng.choice((0.0,0.0001,-0.0001,0.5,-0.5)),count,rng.choice((0,7,9,10,255)),rng.uniform(-120,-80),interval,rng.randrange(50)))
 for interval in (64,128,256,1024):
  half=interval//2
  for count in (half-2,half-1,half,half+1):
   for speed in (0.0,0.0001,-0.0001):
    for substate in (0,9):
     for y in (-103.0,-99.0):cases.append((speed,count,substate,y,interval,rng.randrange(50)))
 for n,case in enumerate(cases):
  a,ac=run(original,True,case);b,bc=run(candidate,False,case)
  if a!=b or ac!=bc:raise AssertionError(f'case {n}, {case}: object={a==b}, calls={ac}/{bc}')
 src=ROOT/'research/environment_state6_no_collision_settle.cpp';ld=ROOT/'research/environment_state6_no_collision_settle.ld';vf=Path(__file__)
 report={'status':'passed','dol_sha1':dol.sha1,'cases':len(cases),'scope':'Pristine-DOL state-6 no-collision path from 0x80032A14 through the common tail for cases where the secondary timer flag remains clear and subobject state is not 8. Verifies vertical-speed threshold/count update, world-position integration, floor test/state-12 call, and the separate +6 internal component advance. Collision return is forced zero; the threshold-raised response and substate-8 path are excluded. Compares full object and state-change call arguments/order.','candidate_symbol':NAME,'isolated_dependencies':['collision helper return forced zero before path entry','0x80030E64 object state change intercepted and resumed'],'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(src.relative_to(ROOT)):sha(src),str(ld.relative_to(ROOT)):sha(ld),str(vf.relative_to(ROOT)):sha(vf)},'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'compile_commands':commands}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'report':str(REPORT)},indent=2))
if __name__=='__main__':main()


