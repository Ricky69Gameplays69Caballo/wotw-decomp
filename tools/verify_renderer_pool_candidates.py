"""Differentially verify the renderer pool initializer and fixed-slot allocator."""
import hashlib, json, random, struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_5, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

ALLOC="func_800AEC50"; INIT="func_800AEBD4"; SCRATCH_INIT="func_800B1950"
ALLOC_START,INIT_START,SCRATCH_START,ERROR_HELPER=0x800AEC50,0x800AEBD4,0x800B1950,0x800B9E08
ALLOC_SERVICE,INIT_SERVICE=0x800B9E80,0x800B2468
SCRATCH_SIZE,SCRATCH_PTR,SCRATCH_STATE_A,SCRATCH_STATE_B=0x801888F0,0x80188650,0x80188654,0x80188658
MEMSET=0x80082874
CURSOR,STORAGE,CAPACITY=0x80188630,0x80188634,0x801888C4
REPORT=ROOT/"build/research/renderer-pool-candidates-verification.json"
SOURCE=ROOT/"research/renderer_pool_candidates.cpp"; LINKER=ROOT/"research/renderer_pool_candidates.ld"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(machine, args=(), cursor=0, storage=0, capacity=0):
 c=machine.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 if args:c.reg_write(UC_PPC_REG_3,args[0])
 c.mem_write(CURSOR,struct.pack(">I",cursor));c.mem_write(STORAGE,struct.pack(">I",storage));c.mem_write(CAPACITY,struct.pack(">I",capacity))
def run_allocator(machine,original):
 c=machine.cpu;trace=[]
 def error(uc,address,size,data):
  trace.append(("overflow",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,error,begin=ERROR_HELPER,end=ERROR_HELPER)
 c.ctl_flush_tb();c.emu_start(ALLOC_START if original else machine.symbols[ALLOC],STOP,count=1000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError("allocator did not return")
 result=(c.reg_read(UC_PPC_REG_3),struct.unpack(">I",c.mem_read(CURSOR,4))[0],trace,tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),c.reg_read(UC_PPC_REG_1))
 c.hook_del(h);return result
def run_initializer(machine,original,capacity,allocation):
 c=machine.cpu;trace=[];diagnostic=(allocation^0x13579bdf)&0xffffffff
 def alloc(uc,address,size,data):
  trace.append(("alloc",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),uc.reg_read(UC_PPC_REG_5)))
  uc.reg_write(UC_PPC_REG_3,allocation);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 def init(uc,address,size,data):
  trace.append(("init",));uc.reg_write(UC_PPC_REG_3,diagnostic);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 h1=c.hook_add(UC_HOOK_CODE,alloc,begin=ALLOC_SERVICE,end=ALLOC_SERVICE);h2=c.hook_add(UC_HOOK_CODE,init,begin=INIT_SERVICE,end=INIT_SERVICE)
 c.ctl_flush_tb();c.emu_start(INIT_START if original else machine.symbols[INIT],STOP,count=1000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError("initializer did not return")
 result=(trace,struct.unpack(">I",c.mem_read(CURSOR,4))[0],struct.unpack(">I",c.mem_read(STORAGE,4))[0],tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_3))
 c.hook_del(h1);c.hook_del(h2);return result
def run_scratch_initializer(machine,original,size,allocation):
 c=machine.cpu;trace=[]
 def alloc(uc,address,insn_size,data):
  trace.append((uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),uc.reg_read(UC_PPC_REG_5)))
  uc.reg_write(UC_PPC_REG_3,allocation);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,alloc,begin=ALLOC_SERVICE,end=ALLOC_SERVICE)
 c.ctl_flush_tb();c.emu_start(SCRATCH_START if original else machine.symbols[SCRATCH_INIT],STOP,count=100000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(f"scratch initializer did not return at {c.reg_read(UC_PPC_REG_PC):#x}")
 result=(trace,struct.unpack(">I",c.mem_read(SCRATCH_PTR,4))[0],struct.unpack(">I",c.mem_read(SCRATCH_STATE_A,4))[0],struct.unpack(">I",c.mem_read(SCRATCH_STATE_B,4))[0],bytes(c.mem_read(allocation,size)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_3))
 c.hook_del(h);return result

def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,linker=load_default_tools();elf,commands=compile_cpp(zig,linker,"renderer_pool_candidates")
 original=PowerPCMachine(dol,{"original":(ALLOC,None),"initializer":(INIT_START,None)})
 candidate=PowerPCMachine(dol,{ALLOC:(0,"gpr"),INIT:(0,None),SCRATCH_INIT:(0,None)},elf=elf)
 allocator_cases=[]
 for cursor in (0,1,7,31,0x7fffffff,0xfffffffe,0xffffffff):
  for capacity in (0,1,8,32,0x7fffffff,0xffffffff):
   for request in (0,1,2,7,8,31,0x7fffffff,0xffffffff):
    for m in (original,candidate):setup(m,(request,),cursor,0x81400000,capacity)
    a=run_allocator(original,True);b=run_allocator(candidate,False)
    if a!=b:raise AssertionError({"allocator":(request,cursor,capacity),"original":a,"candidate":b})
    allocator_cases.append((request,cursor,capacity))
 rng=random.Random(0xAEC50)
 for _ in range(256):
  cursor,capacity,request=(rng.getrandbits(32) for _ in range(3));storage=rng.getrandbits(32)&0xffffffc0
  for m in (original,candidate):setup(m,(request,),cursor,storage,capacity)
  a=run_allocator(original,True);b=run_allocator(candidate,False)
  if a!=b:raise AssertionError({"allocator":(request,cursor,capacity),"original":a,"candidate":b})
  allocator_cases.append((request,cursor,capacity))
 initializer_cases=0
 for capacity in (0,1,2,0x3ffffff,0x4000000,0x7fffffff,0x80000000,0xffffffff):
  for allocation in (0,1,0x80000000,0x81400000,0xffffffff):
   for m in (original,candidate):setup(m,capacity=capacity,cursor=0xdeadbeef,storage=0xa5a5a5a5)
   a=run_initializer(original,True,capacity,allocation);b=run_initializer(candidate,False,capacity,allocation)
   if a!=b:raise AssertionError({"initializer":(capacity,allocation),"original":a,"candidate":b})
   initializer_cases+=1
 scratch_cases=0
 for size in (0,1,3,4,15,16,17,127,256,4096):
  for allocation in (0x81400000,0x81400003,0x817FFFC0,0x81800000):
   for m in (original,candidate):
    setup(m);m.cpu.mem_write(SCRATCH_SIZE,struct.pack(">I",size));m.cpu.mem_write(SCRATCH_PTR,struct.pack(">I",0xA5A5A5A5));m.cpu.mem_write(SCRATCH_STATE_A,struct.pack(">I",0x12345678));m.cpu.mem_write(SCRATCH_STATE_B,struct.pack(">I",0xDEADBEEF))
    m.cpu.mem_write(allocation,bytes((i*37+11)&0xff for i in range(max(size,1))))
   a=run_scratch_initializer(original,True,size,allocation);b=run_scratch_initializer(candidate,False,size,allocation)
   if a!=b:raise AssertionError({"scratch":(size,hex(allocation)),"original":a,"candidate":b})
   scratch_cases+=1
 calls={ALLOC:len(allocator_cases),INIT:initializer_cases,SCRATCH_INIT:scratch_cases}
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":calls,"per_function_addresses":{ALLOC:ALLOC_START,INIT:INIT_START,SCRATCH_INIT:SCRATCH_START},
  "scope":f"Complete 92-byte fixed-slot allocator ({len(allocator_cases)} boundary/random cases) 76-byte pool initializer ({initializer_cases} capacity/allocation cases), and 104-byte scratch-buffer initializer ({scratch_cases} size/alignment cases). Compared return/global state, overflow and allocation/init call traces, callee-saved GPRs and stack. External diagnostic/allocator/init services were intercepted identically.",
  "dependencies":["func_800B9E08 verified diagnostic helper","func_800B9E80 pool backing allocation service","func_800B2468 pool storage initializer","func_800B9E80 scratch allocation service","func_80082874 original DOL memset body"],
  "elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","calls":calls,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()

