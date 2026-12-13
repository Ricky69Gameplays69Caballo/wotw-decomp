"""Differentially verify the renderer resource table cleanup sweep."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_FPR1,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_13,UC_PPC_REG_14
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800C5504";START=0x800C5504;A=0x800C5AEC;B=0x800C5BB0;TABLE=0x8020741C;SIZE=0x40+64*0x64
SOURCE=ROOT/"research/func_800C5504_candidates.cpp";LINKER=ROOT/"research/func_800C5504_candidates.ld";REPORT=ROOT/"build/research/func-800C5504-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m,seed,pattern):
 c=m.cpu;r=random.Random(seed);c.mem_write(TABLE,bytes(r.getrandbits(8) for _ in range(SIZE)))
 for i in range(64):
  p=TABLE+0x40+i*0x64
  active = pattern=="dense" or (pattern=="alternating" and i%2==0) or (pattern=="boundary" and i in (0,1,31,32,62,63)) or (pattern=="random" and r.randrange(3)==0)
  c.mem_write(p+0x1c,struct.pack(">I",int(active)))
  mode=r.choice((-1,0,1,2,0xFFFFFFFF)) if pattern!="empty" else 0
  c.mem_write(p+4,struct.pack(">I",r.choice((0xFFFFFFFF,0,0x3f800000,r.getrandbits(32))) if mode==-1 else (mode&0xffffffff)))
  c.mem_write(p+0x10,struct.pack(">I",r.choice((0,0,1,r.getrandbits(32)))))
  c.mem_write(p,struct.pack(">I",r.choice((0,1,2,r.getrandbits(32)))))
 for i in range(32):c.reg_write(UC_PPC_REG_14+i,r.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
def run(m,entry):
 c=m.cpu;trace=[]
 def hook(uc,addr,size,data):
  if addr in (A,B):
   trace.append((addr,uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),uc.reg_read(UC_PPC_REG_FPR1)))
   uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(entry,STOP,count=50000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
 out=(tuple(trace),bytes(c.mem_read(TABLE,SIZE)),tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_LR))
 c.hook_del(h);return out
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"func_800C5504_candidates")
 old=PowerPCMachine(dol,{NAME:(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=[(seed,pat) for seed in range(24) for pat in ("empty","dense","alternating","boundary","random")]
 for seed,pat in cases:
  setup(old,seed,pat);setup(new,seed,pat);a=run(old,START);b=run(new,new.symbols[NAME])
  if a!=b:raise AssertionError({"seed":seed,"pattern":pat,"calls_equal":a[0]==b[0],"table_equal":a[1]==b[1],"saved_equal":a[2]==b[2],"stack":(a[3],b[3])})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"scope":f"Complete 140-byte 64-slot renderer resource sweep compared in {len(cases)} pristine-DOL cases, with empty, dense, alternating, boundary-slot and deterministic random states. Cleanup helpers were intercepted identically; compared ordered helper addresses/arguments/float bits, full table bytes, callee-saved registers, stack and return address. Helper internals remain separately unresolved.","dependencies":["func_800C5AEC and func_800C5BB0 intercepted at call boundaries"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"routine":NAME},indent=2))
if __name__=="__main__":main()
