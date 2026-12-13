"""Differentially verify loader context cleanup and registry removal."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BD3C0";START=0x800BD3C0;CTX=0x81400000;REGISTRY=0x801FC3A0;REQUEST_RELEASE=0x800C2694;CALLBACK=0x8000F504
SOURCE=ROOT/"research/event_bank_loader_candidates.cpp";LINKER=ROOT/"research/event_bank_loader_candidates.ld";REPORT=ROOT/"build/research/event-bank-cleanup-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def be32(v):return struct.pack(">I",v&0xffffffff)
def setup(m,case):
 request,match,seed,duplicate=case;c=m.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
 context=bytearray((seed*13+i*7)&255 for i in range(0x338));context[0x18:0x1c]=be32(request);c.mem_write(CTX,bytes(context))
 entries=bytearray()
 for i in range(256):entries+=be32(0x81200000+i*0x100)+be32(0x82000000+i*8)
 if match is not None:
  entries[match*8:match*8+4]=be32(CTX)
  if duplicate:entries[255*8:255*8+4]=be32(CTX)
 c.mem_write(REGISTRY,bytes(entries));c.reg_write(UC_PPC_REG_3,CTX);c.reg_write(UC_PPC_REG_4,CALLBACK)
def run(m,original,case):
 c=m.cpu;calls=[]
 def hook(uc,a,size,data):
  if a==REQUEST_RELEASE:
   calls.append(("release-request",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if a==CALLBACK:
   calls.append(("cleanup-callback",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_3,0x12345678);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
 h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb()
 c.emu_start(START if original else m.symbols[NAME],STOP,count=100000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
 out=(tuple(calls),bytes(c.mem_read(REGISTRY,0x800)),bytes(c.mem_read(CTX,0x338)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_3))
 c.hook_del(h);return out
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"event_bank_loader_candidates")
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=[(req,slot,0xBD3C0+i,dup) for i,(req,slot,dup) in enumerate([(0,None,False),(1,None,False),(0,0,False),(1,1,False),(0,127,False),(1,255,False),(1,12,True)])]
 rng=random.Random(0xBD3C0)
 for i in range(80):cases.append((rng.choice((0,1,0x12345678)),rng.choice((None,0,1,17,128,254,255)),0xBD3C0+i+7,rng.choice((False,False,True))))
 for case in cases:
  setup(old,case);setup(new,case);a=run(old,True,case);b=run(new,False,case)
  if a!=b:raise AssertionError({"case":case,"calls":(a[0],b[0]),"registry_equal":a[1]==b[1],"context_equal":a[2]==b[2],"saved":a[3]==b[3],"stack":(a[4],b[4]),"return":(a[5],b[5])})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"scope":f"Complete 160-byte loader cleanup compared in {len(cases)} pristine-DOL cases across null/non-null request handles, registry slot 0 through 255, absent contexts, and duplicate entries. Compared request-release/callback traces, all 256 registry entries, complete context, saved registers, stack and callback return state. Request-release and cleanup callback boundaries were intercepted identically.","dependencies":["func_800C2694 and caller-supplied cleanup callback intercepted at matching boundaries"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"routine":NAME},indent=2))
if __name__=="__main__":main()
