"""Verify asynchronous stream transfer scheduling against the DOL."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9,UC_PPC_REG_10,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR
NAME,ADDRESS="func_800C6D68",0x800C6D68
FLUSH,CACHE,CHANNEL,ARQ,LOG=0x80089D20,0x800C0DE8,0x800C0D88,0x8009B594,0x800C03A8
STREAM=0x816A0000
CASES=[(0,0,0,0,0,0x100,0x8000),(0,1,0,0,0,0x7FFF,0x8000),(0,0xFFFFFFFF,0,0,0,0x1234,0x4000),(1,0,0,0,0,0x1000,0x8000),(1,1,0,1,0x20,0x1801,0x8000),(1,0,1,1,0x8123,0x2400,0x8000),(2,1,0,0,0,0x800,0x8000)]
def build():
 zig,ld=load_default_tools();env=os.environ.copy()
 for key,n in (("ZIG_GLOBAL_CACHE_DIR","c6d68-global"),("ZIG_LOCAL_CACHE_DIR","c6d68-local")):
  p=ROOT/"build"/n;p.mkdir(parents=True,exist_ok=True);env[key]=str(p)
 src=ROOT/"research/func_800C6D68_candidates.cpp";obj=ROOT/"build/research/func_800C6D68.o";elf=ROOT/"build/research/func_800C6D68.elf"
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 args=[str(ld),"-m","elf32ppc","-T",str(ROOT/"research/func_800C6D68.ld"),"--gc-sections","-u",NAME]
 args += [f"--defsym={n}={a:#x}" for n,a in (("DCFlushRange",FLUSH),("func_800C0DE8",CACHE),("func_800C0D88",CHANNEL),("ARQPostRequest",ARQ),("func_800C03A8",LOG))]
 args += [str(obj),"-o",str(elf)];subprocess.run(args,cwd=ROOT,check=True);return elf
def run(dol,elf,candidate,case):
 state,flag,has_extra,extra_flag,extra_size,offset,bufsize=case
 m=PowerPCMachine(dol,{NAME:(ADDRESS,None)},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
 image=bytearray((i*29+0x57)&255 for i in range(0xF0))
 def w32(off,val):image[off:off+4]=(val&0xffffffff).to_bytes(4,"big")
 w32(0x64,flag);w32(0x90,state);w32(0x94,offset);w32(0x98,has_extra);w32(0xE8,extra_size);w32(0x74,extra_flag)
 w32(0x54,0x81700000);w32(0x58,0x81710000);w32(0x5C,0x81800000);w32(0x60,0x81810000);w32(0x9C,0x81900000);image[0x46:0x48]=(0x2345).to_bytes(2,"big")
 c.mem_write(STREAM,bytes(image))
 services=(FLUSH,CACHE,CHANNEL,ARQ,LOG)
 for addr in services:c.mem_write(addr,bytes.fromhex("4e800020"))
 traces=[];cache_result=0x12345678;channel_result=3
 regs={UC_PPC_REG_3:3,UC_PPC_REG_4:cache_result}
 def hook(uc,pc,size,user):
  if pc==FLUSH:traces.append(("flush",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
  elif pc==CACHE:traces.append(("cache",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)));uc.reg_write(UC_PPC_REG_3,cache_result)
  elif pc==CHANNEL:traces.append(("channel",));uc.reg_write(UC_PPC_REG_3,channel_result)
  elif pc==ARQ:traces.append(("arq",tuple(uc.reg_read(r) for r in (UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_6,UC_PPC_REG_7,UC_PPC_REG_8,UC_PPC_REG_9,UC_PPC_REG_10))))
  elif pc==LOG:traces.append(("log",uc.reg_read(UC_PPC_REG_3)))
 c.hook_add(UC_HOOK_CODE,hook)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0);c.reg_write(UC_PPC_REG_3,STREAM)
 c.emu_start(m.symbols[NAME],STOP,count=10000)
 return bytes(c.mem_read(STREAM,0xF0)),traces,tuple(c.reg_read(UC_PPC_REG_0+r) for r in range(14,32)),c.reg_read(UC_PPC_REG_1)
def main():
 elf,dol=build(),Dol(ROOT/"baserom.dol")
 for case in CASES:
  original=run(dol,elf,False,case);candidate=run(dol,elf,True,case)
  if original!=candidate:raise SystemExit(f"state={case[0]} flag={case[1]:#x}: state_equal={original[0]==candidate[0]} calls_equal={original[1]==candidate[1]} regs/stack_equal={original[2:]==candidate[2:]}; traces={original[1]}/{candidate[1]}")
 tracked=["research/func_800C6D68_candidates.cpp","research/func_800C6D68.ld","tools/verify_func_800C6D68.py","tools/ppc_harness.py","tools/dol.py"]
 report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},"comparison":"stream descriptor state, cache/DC-flush calls, every ARQ argument, diagnostic path, callee-saved registers and stack compared for idle, active single/double transfers and unsupported state", "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_800C6D68.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_800C6D68.elf").read_bytes()).hexdigest()}
 (ROOT/"build/research/func-800C6D68-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")
if __name__=="__main__":main()
