"""Differentially verify the complete front-end ring-slot allocator."""
import hashlib,json,os,random,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK,STOP
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC

NAME="func_800CD000";ADDRESS=0x800CD000;CANDIDATE=0x81000000;SDA_BASE=0x802613A0
ENABLED=0x80259E94;INDEX=0x80259E90;CAPACITY=0x80259E8C;BASE=0x80259E88
REPORT=ROOT/"build/research/func-800cd000-verification.json";SOURCE=ROOT/"research/func_800CD000_candidates.cpp";LINKER_SCRIPT=ROOT/"research/func_800CD000_candidate.ld"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(m):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,SDA_BASE)
 c.emu_start(m.symbols[NAME],STOP,count=1000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise RuntimeError("routine failed to return")
 if c.reg_read(UC_PPC_REG_1)!=STACK or c.reg_read(UC_PPC_REG_13)!=SDA_BASE:raise AssertionError("stack/SDA was not preserved")
 if any(c.reg_read(UC_PPC_REG_0+i)!=0 for i in range(14,32)):raise AssertionError("callee-saved GPR changed")
 return c.reg_read(UC_PPC_REG_3)
def put32(m,address,value):m.cpu.mem_write(address,(value&0xffffffff).to_bytes(4,"big"))
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
 zig,linker=load_default_tools();obj=ROOT/"build/research/func_800CD000_candidates.o";elf=ROOT/"build/research/func_800CD000_candidates.elf";env=os.environ.copy()
 for k,n in (("ZIG_GLOBAL_CACHE_DIR","func-800cd000-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800cd000-zig-local")):
  q=ROOT/"build"/n;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
 dol=Dol(ROOT/"baserom.dol");functions={NAME:(ADDRESS,"gpr")};orig=PowerPCMachine(dol,functions);cand=PowerPCMachine(dol,functions,elf=elf);rng=random.Random(0xCD000);cases=[]
 fixed=[(0,0,1,0x80010000),(1,0,1,0x80010000),(1,0xffffffff,1,0x80010000),(1,0xffffffff,0xffffffff,0x80100000),(1,0,2,0x81000000),(1,7,4,0x82000000)]
 scenarios=fixed+[(rng.getrandbits(32),rng.getrandbits(32),rng.randrange(1,0x100000000),0x80000000+rng.randrange(0x2000000)) for _ in range(250)]
 for i,(enabled,index,capacity,base) in enumerate(scenarios):
  for m in (orig,cand):
   put32(m,ENABLED,enabled);put32(m,INDEX,index);put32(m,CAPACITY,capacity);put32(m,BASE,base)
  result_o=invoke(orig);result_c=invoke(cand)
  state_o=tuple(int.from_bytes(orig.cpu.mem_read(a,4),"big") for a in (ENABLED,INDEX,CAPACITY,BASE))
  state_c=tuple(int.from_bytes(cand.cpu.mem_read(a,4),"big") for a in (ENABLED,INDEX,CAPACITY,BASE))
  if result_o!=result_c or state_o!=state_c:raise AssertionError(f"case {i}: result DOL={result_o:#x} candidate={result_c:#x}; globals DOL={state_o} candidate={state_c}")
  cases.append({"enabled":enabled,"index":index,"capacity":capacity,"base":base,"result":result_o,"next_index":state_o[1]})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800CD000_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800CD000_candidates.cpp","research/func_800CD000_candidate.ld","tools/verify_func_800CD000.py")},"scope":"256 DOL differential cases for inactive mode, wrapping and overflowing indexes, and positive capacities; return pointer and all four globals compared, plus stack, SDA, and callee-saved GPR checks."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"function":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
