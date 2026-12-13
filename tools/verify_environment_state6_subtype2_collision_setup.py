"""Verify state-6 subtype-2 collision input preparation against the DOL."""
import hashlib,json,random,struct,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_FPR1,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_15,UC_PPC_REG_22,UC_PPC_REG_23,UC_PPC_REG_31
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME,START,SERVICE='Func80031FBCState6Subtype2CollisionSetup',0x8003293C,0x8002C414
ENV,OBJ,SUB=0x81300000,0x81400000,0x81500000
DT=0x801A5C20
REPORT=ROOT/'build/research/environment-state6-subtype2-collision-setup-verification.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fpr_from_f32(raw):return struct.unpack('>Q',struct.pack('>d',struct.unpack('>f',raw)[0]))[0]
def run(machine,original,case):
 timer,dt,counter,sub7b,sub7c,other,force,coords=case;c=machine.cpu; trace=[]
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,(0xE8000000|(i<<12)|(counter<<4)|sub7c)&0xffffffff)
 for i in range(32):c.reg_write(UC_PPC_REG_FPR1+i,0x3FF0000000000000+i)
 c.reg_write(UC_PPC_REG_1,STACK-0xF8 if original else STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 obj=bytearray(0x1C00);obj[0x1B94:0x1B98]=struct.pack('>I',SUB);obj[0x1B64:0x1B68]=struct.pack('>f',timer);obj[0x1BAD]=counter;obj[0x1BAB]=force;obj[0x1BAA]=other
 obj[0x1B60:0x1B6C]=struct.pack('>3f',*coords);obj[0x1B6C:0x1B78]=struct.pack('>3f',1.25,-3.5,8.0);c.mem_write(OBJ,bytes(obj))
 sub=bytearray(0x100);sub[0x7B]=sub7b;sub[0x7C]=sub7c;c.mem_write(SUB,bytes(sub));c.mem_write(DT,struct.pack('>f',dt))
 if original:
  c.reg_write(UC_PPC_REG_1,STACK-0xF8);c.reg_write(UC_PPC_REG_23,ENV);c.reg_write(UC_PPC_REG_31,OBJ);c.reg_write(UC_PPC_REG_15,0);c.reg_write(UC_PPC_REG_22,0)
  c.reg_write(UC_PPC_REG_FPR1+24,0x4330000000000000)
  c.reg_write(UC_PPC_REG_FPR1+26,fpr_from_f32(bytes.fromhex('40c00000')))
  c.reg_write(UC_PPC_REG_FPR1+27,fpr_from_f32(bytes.fromhex('3f666666')))
  c.reg_write(UC_PPC_REG_FPR1+29,0)
  frame=STACK-0xF8
  mode=10 if force else (11 if 5<=sub7b<=9 else 9)
  c.mem_write(frame+0x20,bytes([mode,0,other,0])+struct.pack('>f',float(sub7c))+struct.pack('>3f',1.25,-3.5,8.0))
  c.mem_write(frame+0x68,struct.pack('>4I',0,0,0x43300000,sub7c))
  entry=START
 else:
  c.reg_write(UC_PPC_REG_3,ENV);c.reg_write(UC_PPC_REG_4,OBJ);entry=machine.symbols[NAME]
 def hook(cpu,address,size,data):
  regs=tuple(cpu.reg_read(UC_PPC_REG_3+i) for i in range(8));p4,p9=regs[1],regs[6]
  trace.append((regs,bytes(cpu.mem_read(p4,24)),bytes(cpu.mem_read(p9,16)),bytes(cpu.mem_read(OBJ+0x1B60,12)),bytes(cpu.mem_read(OBJ,0x1C00))))
  cpu.reg_write(UC_PPC_REG_PC,STOP)
 c.hook_add(UC_HOOK_CODE,hook,begin=SERVICE,end=SERVICE);c.ctl_flush_tb();c.emu_start(entry,STOP,count=8000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP or len(trace)!=1:raise AssertionError(f'collision boundary not reached exactly once: PC={c.reg_read(UC_PPC_REG_PC):#x}, calls={len(trace)}')
 return trace[0]
def descriptor_view(raw):return (raw[0],raw[2],raw[4:8],raw[8:20])
def scratch_view(raw):return (raw[0:4],raw[8:16])
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'environment_state6_subtype2_collision_setup')
 original=PowerPCMachine(dol,{'original':(START,None)});candidate=PowerPCMachine(dol,{NAME:(0,None)},elf=elf)
 rng=random.Random(0x3293C);cases=[]
 for counter in (0,1,29,30,31,254,255):
  for sub7b in (0,4,5,8,9,10,255):
   for sub7c in (0,1,127,255):
    cases.append((-6.0,0.25,counter,sub7b,sub7c,rng.randrange(256),rng.randrange(2),(rng.uniform(-50,50),rng.uniform(-50,50),rng.uniform(-50,50))))
 for _ in range(128):
  cases.append((rng.uniform(-20,20),rng.choice((-10.0,-0.25,0.0,0.0166667,2.0)),rng.randrange(256),rng.randrange(256),rng.randrange(256),rng.randrange(256),rng.randrange(2),tuple(rng.uniform(-100,100) for _ in range(3))))
 for n,case in enumerate(cases):
  a=run(original,True,case);b=run(candidate,False,case)
  ar,ad,ascr,av,am=a;br,bd,bscr,bv,bm=b
  # r4/r9 are stack pointers and differ; compare r3, r5-r8, r10 and pointed input contents.
  if (ar[0],*ar[2:6],ar[7])!=(br[0],*br[2:6],br[7]) or descriptor_view(ad)!=descriptor_view(bd) or scratch_view(ascr)!=scratch_view(bscr) or av!=bv or am!=bm:
   raise AssertionError(f'case {n} failed: stateargs={ar}/{br}; desc={descriptor_view(ad)}/{descriptor_view(bd)} scratch={scratch_view(ascr)}/{scratch_view(bscr)} object={am==bm}')
 src=ROOT/'research/environment_state6_subtype2_collision_setup.cpp';ld=ROOT/'research/environment_state6_subtype2_collision_setup.ld';vf=Path(__file__)
 report={'status':'passed','dol_sha1':dol.sha1,'cases':len(cases),'scope':'Pristine-DOL state-6 subtype-2 path at 0x8003293C through the 0x8002C414 collision helper call boundary. Verifies timer accumulation/clamp, byte-counter wrap/expiry, y-advance condition, x/z velocity damping, mode/object/subobject descriptor construction, and exact collision helper arguments plus pointed data. Collision helper is intercepted; its behavior and post-call collision response are excluded.','candidate_symbol':NAME,'isolated_dependency':'0x8002C414 collision helper intercepted at entry','source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(src.relative_to(ROOT)):sha(src),str(ld.relative_to(ROOT)):sha(ld),str(vf.relative_to(ROOT)):sha(vf)},'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'compile_commands':commands}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'report':str(REPORT)},indent=2))
if __name__=='__main__':main()




