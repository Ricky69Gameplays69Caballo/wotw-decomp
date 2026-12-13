"""Differentially verify renderer interpolation curve evaluation."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_FPR1,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_13,UC_PPC_REG_14,UC_PPC_REG_FPR14
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800C5EA0";START=0x800C5EA0;P=0x816A0000;Q=0x816A0100;SDA=0x802613A0
SOURCE=ROOT/"research/func_800C5EA0_candidates.cpp";LINKER=ROOT/"research/func_800C5EA0_candidates.ld";REPORT=ROOT/"build/research/func-800C5EA0-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def state_for_mode(mode,variant):
 first,last={1:(1.0,1.0),2:(-1.0,1.0),3:(-1.0,-1.0),4:(1.0,-1.0)}[mode]
 if variant==1:first,last=first*0.5,last*0.5
 elif variant==2:first,last=first*4.0,last*4.0
 elif variant==3:first,last=float("nan"),1.0
 elif variant==4:first,last=float("-inf"),float("inf")
 elif variant==5:first,last=float("inf"),float("-inf")
 return (first,0.25,last,0.75,1.0,0.0)
def setup(m,case):
 seed,posmode,curvemode,zero_den,variant=case;c=m.cpu;r=random.Random(seed)
 pos=state_for_mode(posmode,variant);curve=state_for_mode(curvemode,variant)
 if zero_den:pos=(pos[0],pos[1],0.0,pos[3],pos[4],pos[5])
 c.mem_write(P,b''.join(struct.pack(">f",x) for x in pos)+bytes(0x24))
 c.mem_write(Q,b''.join(struct.pack(">f",x) for x in curve)+bytes(0x24))
 if zero_den:c.mem_write(Q+8,struct.pack(">f",0.0))
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
 for i in range(32):c.reg_write(UC_PPC_REG_FPR1+i,r.getrandbits(64))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,SDA);c.reg_write(UC_PPC_REG_3,P);c.reg_write(UC_PPC_REG_4,Q)
def run(m,entry):
 c=m.cpu;trace=[]
 def hook(uc,addr,size,data):
  if addr==0x800C603C:trace.append((addr,bytes(uc.mem_read(uc.reg_read(UC_PPC_REG_3),0x0c))))
  elif addr==0x800811DC:trace.append((addr,uc.reg_read(UC_PPC_REG_FPR1)))
  elif addr==0x800C03A8:trace.append((addr,uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
 h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(entry,STOP,count=100000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
 out=(tuple(trace),bytes(c.mem_read(P,0x30)),bytes(c.mem_read(Q,0x30)),tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)),tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),c.reg_read(UC_PPC_REG_FPR1),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_LR))
 c.hook_del(h);return out
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"func_800C5EA0_candidates")
 old=PowerPCMachine(dol,{NAME:(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=[(0x5EA0+i*17+p*5+q, p,q,z,v) for i in range(4) for p in range(1,5) for q in range(1,5) for z in (0,1) for v in range(6)]
 for case in cases:
  setup(old,case);setup(new,case);a=run(old,START);b=run(new,new.symbols[NAME])
  if a!=b:raise AssertionError({"case":case,"trace_equal":a[0]==b[0],"trace":(a[0],b[0]),"position_equal":a[1]==b[1],"curve_equal":a[2]==b[2],"gpr":a[3]==b[3],"fpr":a[4]==b[4],"return":(a[5],b[5]),"stack":(a[6],b[6])})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"scope":f"Complete 412-byte two-curve interpolation routine compared in {len(cases)} pristine-DOL cases across all four finite C603C selector classes for both curves, zero-denominator repair, scaled values, and unordered/infinite input pairs. Original func_800C603C and func_800811DC ran directly. Compared ordered helper inputs, complete curve records, callee-saved GPR/FPR state, return float, stack, and return address. Invalid selector states that fall through with uninitialized FPR values are not claimed.","dependencies":["func_800C603C and func_800811DC executed from pristine DOL; logger remains on the invalid-selector-only path"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"routine":NAME},indent=2))
if __name__=="__main__":main()
