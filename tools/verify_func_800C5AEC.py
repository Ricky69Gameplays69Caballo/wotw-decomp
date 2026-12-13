"""Differentially verify the resource-driven renderer frame update."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_FPR1,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_13,UC_PPC_REG_14,UC_PPC_REG_FPR14
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800C5AEC";START=0x800C5AEC;TABLE=0x8020741C;RENDERERS=0x80204E1C;SDA=0x802613A0
SOURCE=ROOT/"research/func_800C5AEC_candidates.cpp";LINKER=ROOT/"research/func_800C5AEC_candidates.ld";REPORT=ROOT/"build/research/func-800C5AEC-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m,case):
 seed,index,enabled,first,second,value,factor=case;c=m.cpu;r=random.Random(seed)
 c.mem_write(TABLE,bytes(r.getrandbits(8) for _ in range(0x40+64*0x64)))
 c.mem_write(RENDERERS,bytes(r.getrandbits(8) for _ in range(0x98*4)))
 c.mem_write(TABLE+index*0x64+0x5c,struct.pack(">I",enabled));c.mem_write(TABLE+index*0x64,struct.pack(">Iii",first,second,0))
 c.mem_write(0x80259718,struct.pack(">I",factor))
 for i in range(14,32):c.reg_write(UC_PPC_REG_14+i-14,r.getrandbits(32))
 for i in range(18):c.reg_write(UC_PPC_REG_FPR14+i,r.getrandbits(64))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,SDA);c.reg_write(UC_PPC_REG_3,index);c.reg_write(UC_PPC_REG_4,0);c.reg_write(UC_PPC_REG_FPR1,struct.unpack(">Q",struct.pack(">d",value))[0])
def run(m,entry):
 c=m.cpu;trace=[]
 def hook(uc,addr,size,data):
  if addr==0x800C0E60:trace.append((addr,uc.reg_read(UC_PPC_REG_FPR1)))
  elif addr==0x800C5A8C:trace.append((addr,uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
 h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(entry,STOP,count=50000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
 out=(tuple(trace),bytes(c.mem_read(TABLE,0x40+64*0x64)),bytes(c.mem_read(RENDERERS,0x98*4)),bytes(c.mem_read(0x80259718,0x20)),tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)),tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_LR))
 c.hook_del(h);return out
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"func_800C5AEC_candidates")
 old=PowerPCMachine(dol,{NAME:(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 high=struct.unpack(">f",dol.read(0x800F9A44,4))[0];low=struct.unpack(">f",dol.read(0x800F9A48,4))[0]
 def f32(bits):return struct.unpack(">f",bits.to_bytes(4,"big"))[0]
 hi_bits=int.from_bytes(dol.read(0x800F9A44,4),"big");lo_bits=int.from_bytes(dol.read(0x800F9A48,4),"big");cut_bits=int.from_bytes(dol.read(0x800F9120,4),"big")
 vals=[-100.0,-1.0,0.0,0.25,1.0,100.0,high,low,f32(hi_bits-1),f32(hi_bits+1),f32(1),f32(0x80000001),f32(cut_bits-1),f32(cut_bits),f32(cut_bits+1),float("nan"),float("inf"),float("-inf")]
 cases=[]
 for seed in range(8):
  for i,v in enumerate(vals):cases.append((0x5AEC+seed*31+i,(seed*7+i)%64,1,seed%4,(seed+1)%4, v, 0x3f800000 if seed%2==0 else 0x3f000000))
 rng=random.Random(0x5AEC);cases += [(rng.getrandbits(32),rng.randrange(64),rng.randrange(2),rng.randrange(4),rng.choice((-1,0,1,2,3)),rng.uniform(-10,10),rng.choice((0x3f000000,0x3f800000,0x40000000))) for _ in range(32)]
 for case in cases:
  setup(old,case);setup(new,case);a=run(old,START);b=run(new,new.symbols[NAME])
  if a!=b:raise AssertionError({"case":case,"trace":(a[0],b[0]),"table_equal":a[1]==b[1],"objects_equal":a[2]==b[2],"object_diffs":[(i,a[2][i],b[2][i]) for i in range(len(a[2])) if a[2][i]!=b[2][i]][:24],"global_equal":a[3]==b[3],"gpr_equal":a[4]==b[4],"fpr_equal":a[5]==b[5],"stack":(a[6],b[6])})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"scope":f"Complete 196-byte renderer time update compared in {len(cases)} pristine-DOL cases across inactive/active resource slots, first/second renderer IDs, range boundaries, infinities, NaN, and varied frame scales. The original func_800C0E60 and func_800C5A8C ran directly. Compared full resource table, renderer object records, SDA globals, callee-saved GPR/FPR state, stack, and return address.","dependencies":["func_800C0E60 and func_800C5A8C executed from pristine DOL"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"routine":NAME},indent=2))
if __name__=="__main__":main()
