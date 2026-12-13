"""Differentially verify the full renderer resource update routine."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_FPR1,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_13,UC_PPC_REG_14,UC_PPC_REG_FPR14
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800C5BB0";START=0x800C5BB0;TABLE=0x8020741C;RENDERERS=0x80204E1C;TRACK=0x80204504;SDA=0x802613A0
WATCH=(0x800C0EBC,0x800810E4,0x800C5A54,0x800C5AEC,0x800C603C,0x800811DC,0x800C03A8)
SOURCE=ROOT/"research/func_800C5BB0_candidates.cpp";LINKER=ROOT/"research/func_800C5BB0_candidates.ld";REPORT=ROOT/"build/research/func-800C5BB0-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fbits(v):return struct.pack(">f",v)
def setup(m,case):
 seed,index,active,mode,far,second,fade,global_curve=case;c=m.cpu;r=random.Random(seed)
 c.mem_write(TABLE,bytes(r.getrandbits(8) for _ in range(0x40+64*0x64)));c.mem_write(RENDERERS,bytes(r.getrandbits(8) for _ in range(0x98*4)))
 c.mem_write(TRACK,bytes(0x80));c.mem_write(TRACK,fbits(0.0)+fbits(0.0)+fbits(1.0)+fbits(1.0)+fbits(0.0)+fbits(1.0)+fbits(0.0)+fbits(1.0)+fbits(0.0))
 c.mem_write(TABLE+index*0x64+0x00,struct.pack(">I",0));c.mem_write(TABLE+index*0x64+0x04,struct.pack(">i",second))
 ent=TABLE+index*0x64
 vals={0x08:(4.0,4.0,1.0,0.5)[far],0x0c:(100.0,1.0,100.0,100.0)[far],0x10:2.0,0x14:(0.2,1.0,5.0,20.0,-2.25,0.0)[seed%6]+(1.0 if mode==0 else 0.0),0x18:(0.3,2.0,2.0,4.0,1.5,0.0)[seed%6]+(2.0 if mode==0 else 0.0),0x1c:(0.1,3.0,1.0,5.0,0.25,0.0)[seed%6]+(3.0 if mode==0 else 0.0),0x20:3.0,0x24:4.0,0x28:5.0,0x30:0.3 if fade else 0.0,0x34:0.2 if fade else 0.0,0x44:1.0,0x5c:float(active)}
 for off,v in vals.items():c.mem_write(ent+off,struct.pack(">f",v) if off not in (0x5c,) else struct.pack(">I",int(v)))
 c.mem_write(ent+0x2c,struct.pack(">I",mode));c.mem_write(ent+0x38,struct.pack(">I",(seed%7)+1));c.mem_write(ent+0x3c,struct.pack(">I",0xdeadbeef))
 # The first vector is relative to this origin for mode zero; the second stays world-space.
 c.mem_write(TRACK,fbits(1.0)+fbits(2.0)+fbits(3.0)+fbits(0.0)+fbits(0.0)+fbits(0.0)+fbits(0.0)+fbits(0.0)+fbits(0.0))
 c.mem_write(TRACK+0x0c,fbits(0.0)+fbits(0.0)+fbits(1.0)+fbits(1.0)+fbits(0.0)+fbits(1.0)+fbits(0.0)+fbits(1.0)+fbits(0.0))
 c.mem_write(0x8025971c,fbits(1.0 if seed%2==0 else 2.0));c.mem_write(0x80259720,struct.pack(">I",global_curve))
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
 for i in range(32):c.reg_write(UC_PPC_REG_FPR1+i,r.getrandbits(64))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,SDA);c.reg_write(UC_PPC_REG_3,index);c.reg_write(UC_PPC_REG_4,second)
def run(m,entry):
 c=m.cpu;trace=[]
 def hook(uc,addr,size,data):
  r3=uc.reg_read(UC_PPC_REG_3);r4=uc.reg_read(UC_PPC_REG_4)
  if addr in (0x800C5EA0,m.symbols.get("func_800C5EA0")):trace.append((0x800C5EA0,bytes(uc.mem_read(r3,12)),r4,bytes(uc.mem_read(r4,0x24))))
  elif addr==0x800C0EBC:trace.append((addr,bytes(uc.mem_read(r3,12)),bytes(uc.mem_read(r4,12))))
  elif addr==0x800810E4:trace.append((addr,uc.reg_read(UC_PPC_REG_FPR1)))
  elif addr==0x800C5EA0:trace.append((addr,bytes(uc.mem_read(r3,12)),r4,bytes(uc.mem_read(r4,0x24))))
  elif addr==0x800C603C:trace.append((addr,bytes(uc.mem_read(r3,12))))
  elif addr==0x800811DC:trace.append((addr,r3))
  elif addr==0x800C5A54:trace.append((addr,r3,tuple(uc.reg_read(UC_PPC_REG_FPR1+i) for i in range(4))))
  elif addr==0x800C5AEC:trace.append((addr,r3,uc.reg_read(UC_PPC_REG_FPR1)))
  elif addr==0x800C03A8:trace.append((addr,r3,r4))
 h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(entry,STOP,count=200000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
 out=(tuple(trace),bytes(c.mem_read(TABLE,0x40+64*0x64)),bytes(c.mem_read(RENDERERS,0x98*4)),bytes(c.mem_read(TRACK,0x80)),bytes(c.mem_read(0x80189DDC,0x40)),bytes(c.mem_read(0x80259718,0x100)),tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)),tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_LR))
 c.hook_del(h);return out
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"func_800C5BB0_candidates",(ROOT/"research/func_800C5EA0_candidates.cpp",))
 old=PowerPCMachine(dol,{NAME:(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=[]
 for seed in range(12):
  for active in (0,1):
   for mode in (0,1):
    for range_id in range(4):
     cases.append((seed*31+mode*7+active*3+range_id,seed%64,active,mode,range_id,(-1 if seed%3==0 else 1),seed%2,(seed//2)%2))
 rng=random.Random(0x5BB0)
 for j in range(64):
  seed=rng.randrange(10000)
  cases.append((seed,rng.randrange(64),rng.randrange(2),rng.randrange(2),rng.randrange(4),rng.choice((-1,0,1,2)),rng.randrange(2),rng.randrange(2)))
 for case in cases:
  setup(old,case);setup(new,case);a=run(old,START);b=run(new,new.symbols[NAME])
  if a!=b:raise AssertionError({"case":case,"trace_equal":a[0]==b[0],"trace":(a[0],b[0]),"table":a[1]==b[1],"renderer":a[2]==b[2],"track":a[3]==b[3],"secondary":a[4]==b[4],"sda":a[5]==b[5],"gpr":a[6]==b[6],"fpr":a[7]==b[7],"stack":(a[8],b[8])})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"scope":f"Complete 752-byte renderer resource update routine compared in {len(cases)} pristine-DOL cases over inactive/active records, relative/world-space position mode, both curve tables, near/far distance, optional second renderer, fade values, and global curve control. Direct DOL dependencies were watched and run unchanged; compared their ordered arguments/FPR state, resource table, renderer objects, curve data, SDA globals, callee-saved GPR/FPR registers, stack, and return address.","dependencies":["func_800C5EA0 executed as the independently verified C candidate; func_800C0EBC, sqrt, func_800C5A54, func_800C5AEC, func_800C603C, func_800811DC, and func_800C03A8 executed from pristine DOL"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str((ROOT/"research/func_800C5EA0_candidates.cpp").relative_to(ROOT)):sha(ROOT/"research/func_800C5EA0_candidates.cpp"),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"routine":NAME},indent=2))
if __name__=="__main__":main()
