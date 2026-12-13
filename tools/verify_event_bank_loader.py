"""Differentially verify the PSH/PSK event-bank loader."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9,UC_PPC_REG_10,UC_PPC_REG_13,UC_PPC_REG_14,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BCFBC";START=0x800BCFBC;SIZE_CB=0x8000C498;ALLOC_CB=0x8000F4C8;LOGGER=0x800BF4C4
PATH_A,PATH_B,BUFFER=0x81300000,0x81300100,0x81310000
REGISTRY=0x801FC3A0;FALLBACK_ALLOC=0x802497FC;POOL_COUNT=0x80259700;POOL_FLAG=0x80259704;FALLBACK_SIZE=0x80249F34;POOL=0x80255078;CONTEXT=0x81400000
REPORT=ROOT/"build/research/event-bank-loader-verification.json"
SOURCE=ROOT/"research/event_bank_loader_candidates.cpp";LINKER=ROOT/"research/event_bank_loader_candidates.ld"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def be32(v):return struct.pack(">I",v&0xffffffff)
def setup(machine,case,seed):
 c=machine.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
 size,alloc_result,alloc_fn,fallback_size,occupied=case
 args=(PATH_A,PATH_B,0x8000C534,0x8000C620,0x8000C684,0x8000C648,SIZE_CB,alloc_fn)
 for reg,val in zip((UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9,UC_PPC_REG_10),args):c.reg_write(reg,val)
 c.mem_write(PATH_A,b"audio/event/test.psh\0");c.mem_write(PATH_B,b"audio/event/test.psk\0")
 c.mem_write(REGISTRY,bytes(0x800))
 for i in occupied:c.mem_write(REGISTRY+i*8,be32(0x81200000+i*0x100))
 c.mem_write(FALLBACK_ALLOC,be32(0));c.mem_write(FALLBACK_SIZE,be32(fallback_size));c.mem_write(POOL_COUNT,be32(0));c.mem_write(POOL_FLAG,be32(0));c.mem_write(CONTEXT,bytes((seed*5+i*7)&255 for i in range(0x338)))
 c.mem_write(POOL,bytes((seed*5+i*7)&255 for i in range(0x338)))
 c.mem_write(BUFFER,bytes((seed*3+i*9)&255 for i in range(0x40)))
 return size,alloc_result

def run(machine,original,case):
 c=machine.cpu;size_result,alloc_result=case[:2];calls=[]
 def hook(uc,address,insn_size,data):
  if address==0x800825F8:
   dst=uc.reg_read(UC_PPC_REG_3);fmtptr=uc.reg_read(UC_PPC_REG_4)
   fmt=bytes(uc.mem_read(fmtptr,0x100)).split(b"\0",1)[0]
   value=uc.reg_read(UC_PPC_REG_5)
   if b"%d" in fmt:
    signed=value if value<0x80000000 else value-0x100000000
    rendered=fmt.replace(b"%d",str(signed).encode(),1)
   elif b"%s" in fmt:
    name=bytes(uc.mem_read(value,0x100)).split(b"\0",1)[0]
    rendered=fmt.replace(b"%s",name,1)
   else:rendered=fmt
   uc.mem_write(dst,rendered+b"\0");calls.append(("sprintf",fmt,rendered))
   uc.reg_write(UC_PPC_REG_3,len(rendered));uc.reg_write(UC_PPC_REG_5,0x800825F8)
   uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if address==SIZE_CB:
   calls.append(("size",bytes(uc.mem_read(uc.reg_read(UC_PPC_REG_3),64)).split(b"\0",1)[0]))
   uc.reg_write(UC_PPC_REG_3,size_result);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if address==0x800BF25C:
   calls.append(("context-pool",))
   uc.reg_write(UC_PPC_REG_3,CONTEXT);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if address==ALLOC_CB:
   calls.append(("alloc",tuple(uc.reg_read(r) for r in (UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5))))
   uc.reg_write(UC_PPC_REG_3,alloc_result);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if address==0x800BF39C:
   calls.append(("start-state",uc.reg_read(UC_PPC_REG_3)))
   uc.reg_write(UC_PPC_REG_3,0);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
  if address==LOGGER:
   ptr=uc.reg_read(UC_PPC_REG_3);msg=bytes(uc.mem_read(ptr,0x100)).split(b"\0",1)[0]
   calls.append(("log",msg));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb()
 c.emu_start(START if original else machine.symbols[NAME],STOP,count=200000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(f"{NAME} stopped at {c.reg_read(UC_PPC_REG_PC):#x}")
 context=CONTEXT
 result=(tuple(calls),c.reg_read(UC_PPC_REG_3),bytes(c.mem_read(REGISTRY,0x800)),bytes(c.mem_read(context,0x338)),bytes(c.mem_read(BUFFER,0x40)),bytes(c.mem_read(FALLBACK_SIZE,4)),bytes(c.mem_read(POOL_COUNT,4)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1))
 c.hook_del(h);return result

def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\\n')
 dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"event_bank_loader_candidates")
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 cases=[]
 for size in (0,-1):cases.append((size,BUFFER,ALLOC_CB,0,[]))
 cases.append((128,BUFFER,0,0,[]))
 for occupied in ([],[0],[0,1,3,5,17]):
  for fallback_size,alloc_fn in ((0,ALLOC_CB),(ALLOC_CB,0)):
   for alloc_result in (0,BUFFER):
    for size in (1,64,255,4096):cases.append((size,alloc_result,alloc_fn,fallback_size,occupied))
 rng=random.Random(0xBCFBC)
 for i in range(24):
  occupied=sorted(rng.sample(range(48),rng.randrange(0,12)))
  fb=rng.choice((0,ALLOC_CB));fn=ALLOC_CB if fb==0 else 0
  cases.append((rng.choice((1,2,63,64,65,127,128,255,256,0x1000)),rng.choice((0,BUFFER)),fn,fb,occupied))
 for i,case in enumerate(cases):
  for machine in (old,new):setup(machine,case,0xBCFBC+i)
  
  try:a=run(old,True,case)
  except Exception as e:raise RuntimeError({"case":i,"original_input":case,"error":str(e),"pc":hex(old.cpu.reg_read(UC_PPC_REG_PC)),"r3r10":[hex(old.cpu.reg_read(r)) for r in (UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9,UC_PPC_REG_10,UC_PPC_REG_13)]})
  try:b=run(new,False,case)
  except Exception as e:raise RuntimeError({"case":i,"candidate_input":case,"error":str(e)})
  if a!=b:raise AssertionError({"case":i,"input":case,"calls_original":a[0],"calls_candidate":b[0],"return":(hex(a[1]),hex(b[1])),"registry_equal":a[2]==b[2],"context_diffs":[j for j,(x,y) in enumerate(zip(a[3],b[3])) if x!=y][:16],"buffer_equal":a[4]==b[4],"fallback":(a[5:7],b[5:7]),"saved":a[7]==b[7],"stack":(a[8],b[8])})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"scope":f"Complete 548-byte event-bank loader compared in {len(cases)} pristine-DOL cases across missing/invalid sizes, missing allocator, null/successful allocations, normal/fallback allocators and varied occupied registry slots. Compared callback/log trace, return, all registry bytes, complete loader context, allocated buffer, fallback globals, callee-saved GPRs and stack. File-size callback, allocation callback, logging, context-pool allocator, sprintf and start-state check were intercepted consistently. strcpy executed from the pristine DOL; start-state check was held at zero to avoid entering asynchronous file loading.","dependencies":["file-size callback, allocation callback, logger, context-pool allocator, sprintf, and start-state check intercepted identically in original and candidate runs","strcpy executed from the pristine DOL in both runs; start-state check returned zero"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":len(cases),"routine":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
