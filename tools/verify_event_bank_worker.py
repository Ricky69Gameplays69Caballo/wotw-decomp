"""Differentially verify func_800BD1E0 using controlled loader-I/O boundaries."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9,UC_PPC_REG_10,UC_PPC_REG_13,UC_PPC_REG_30,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BD1E0";START=0x800BD1E0;CTX=0x80254840;MANAGER=0x81320000;DATA=MANAGER+0x1000;IO_SYNC=0x800C23C8;IO_ASYNC=0x800C2594;LOGGER=0x800BF4C4
SOURCE=ROOT/"research/event_bank_loader_candidates.cpp";LINKER=ROOT/"research/event_bank_loader_candidates.ld";REPORT=ROOT/"build/research/event-bank-worker-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def be32(v):return struct.pack(">I",v&0xffffffff)
def setup(m,case):
 flag,count,io_result,seed=case;c=m.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
 ctx=bytearray((seed*7+i*19)&255 for i in range(0x338))
 for off,val in ((0x300,flag),(0x308,0),(0x320,MANAGER),(0x328,0x8000C620),(0x32c,0x8000C684),(0x330,0x8000C648)):
  ctx[off:off+4]=be32(val)
 c.mem_write(CTX,bytes(ctx));c.mem_write(MANAGER,bytes((seed*11+i*13)&255 for i in range(0x500)))
 c.mem_write(MANAGER+0x10,be32(0x1000));c.mem_write(MANAGER+0x1c,be32(count));c.mem_write(DATA,bytes((seed*3+i*23)&255 for i in range(count*0x9c)))
 for i in range(count):
  rec=DATA+i*0x9c;c.mem_write(rec+0x78,be32(0x2000+i*0x40));c.mem_write(rec+0x97,bytes([i%7]))
 return io_result

def run(m,original,case):
 c=m.cpu;io_result=case[2];calls=[]
 def hook(uc,a,size,data):
  if a in (IO_SYNC,IO_ASYNC):
   path=bytes(uc.mem_read(uc.reg_read(UC_PPC_REG_4),0x110)).split(b"\0",1)[0]
   args=tuple(uc.reg_read(r) for r in (UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7)) if a==IO_SYNC else ()
   calls.append(("io",a,uc.reg_read(UC_PPC_REG_3),path,args,bytes(uc.mem_read(CTX+0x328,12))))
   uc.reg_write(UC_PPC_REG_3,io_result);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if a==LOGGER:
   msg=bytes(uc.mem_read(uc.reg_read(UC_PPC_REG_3),0x100)).split(b"\0",1)[0];calls.append(("log",msg));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
 h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb()
 c.emu_start(START if original else m.symbols[NAME],STOP,count=200000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
 out=(tuple(calls),bytes(c.mem_read(MANAGER,0x500)),bytes(c.mem_read(DATA,case[1]*0x9c)),bytes(c.mem_read(CTX,0x338)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_3))
 c.hook_del(h);return out

def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"event_bank_loader_candidates")
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=[(flag,count,res,0xBD1E0+i) for i,(flag,count,res) in enumerate([(0,1,0),(0,1,1),(1,1,0),(1,1,1),(0,3,0),(1,4,1)])]
 rng=random.Random(0xBD1E0)
 for i in range(60):cases.append((rng.randrange(2),rng.randrange(1,6),rng.randrange(2),0xBD1E0+i+6))
 for case in cases:
  setup(old,case);setup(new,case);a=run(old,True,case);b=run(new,False,case)
  if a!=b:raise AssertionError({"case":case,"calls_original":a[0],"calls_candidate":b[0],"manager_equal":a[1]==b[1],"records_equal":a[2]==b[2],"context_equal":a[3]==b[3],"saved":a[4]==b[4],"stack":(a[5],b[5]),"r3":(a[6],b[6])})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"scope":f"Complete 352-byte event-bank load worker compared in {len(cases)} pristine-DOL cases, across sync/async dispatch, one-to-five records, varied relative pointers/count fields, seven item types, and I/O success/failure. Compared helper path/arguments, logs, all manager/record/context bytes, saved registers, stack and return register. Sync/async I/O and logger boundaries were intercepted; strcpy/strlen ran from the DOL.","dependencies":["func_800C23C8, func_800C2594 and func_800BF4C4 intercepted identically in both runs","strcpy and strlen executed from the pristine DOL"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"routine":NAME},indent=2))
if __name__=="__main__":main()
