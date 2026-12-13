"""Differentially verify func_800C951C's error reset and config dispatch."""
import hashlib,json,os,random,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK,STOP
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC

NAME="func_800C951C";ADDRESS=0x800C951C;SDA_BASE=0x802613A0;ERROR=0x80259F48;OUT=0x81610000;ARG=0x81611000;CONFIG=0x81612000
REPORT=ROOT/"build/research/func-800c951c-verification.json";SOURCE=ROOT/"research/func_800C951C_candidates.cpp";LINKER_SCRIPT=ROOT/"research/func_800C951C_candidate.ld"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(m,out,arg,config):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,SDA_BASE)
 c.reg_write(UC_PPC_REG_3,out);c.reg_write(UC_PPC_REG_0+4,arg);c.reg_write(UC_PPC_REG_0+5,config)
 c.emu_start(m.symbols[NAME],STOP,count=1000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise RuntimeError("routine failed to return")
 if c.reg_read(UC_PPC_REG_1)!=STACK or c.reg_read(UC_PPC_REG_13)!=SDA_BASE:raise AssertionError("stack or SDA not preserved")
 if any(c.reg_read(UC_PPC_REG_0+i)!=0 for i in range(14,32)):raise AssertionError("callee-saved GPR changed")
 return c.reg_read(UC_PPC_REG_3)
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
 zig,linker=load_default_tools();obj=ROOT/"build/research/func_800C951C_candidates.o";elf=ROOT/"build/research/func_800C951C_candidates.elf";env=os.environ.copy()
 for k,n in (("ZIG_GLOBAL_CACHE_DIR","func-800c951c-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800c951c-zig-local")):
  q=ROOT/"build"/n;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
 dol=Dol(ROOT/"baserom.dol");functions={NAME:(ADDRESS,"gpr")};orig=PowerPCMachine(dol,functions);cand=PowerPCMachine(dol,functions,elf=elf);rng=random.Random(0xC951C);cases=[]
 for i in range(256):
  out=(0 if i%7==0 else OUT);arg=rng.getrandbits(32);initial_error=rng.getrandbits(32);initial=bytes(rng.randrange(256) for _ in range(0x40))
  for m in (orig,cand):m.cpu.mem_write(ERROR,initial_error.to_bytes(4,"big"));m.cpu.mem_write(CONFIG,initial);m.cpu.mem_write(OUT,bytes.fromhex("11223344"))
  result_o=invoke(orig,out,arg,CONFIG);result_c=invoke(cand,out,arg,CONFIG)
  obj_o=bytes(orig.cpu.mem_read(CONFIG,0x40));obj_c=bytes(cand.cpu.mem_read(CONFIG,0x40));err_o=int.from_bytes(orig.cpu.mem_read(ERROR,4),"big");err_c=int.from_bytes(cand.cpu.mem_read(ERROR,4),"big")
  out_o=bytes(orig.cpu.mem_read(OUT,4));out_c=bytes(cand.cpu.mem_read(OUT,4))
  expected=bytearray(initial);expected[4:8]=(0x2000).to_bytes(4,"big")
  if result_o!=result_c or result_o!=0 or obj_o!=obj_c or obj_o!=bytes(expected) or err_o!=0 or err_c!=0 or out_o!=out_c or out_o!=bytes.fromhex("11223344"):
   raise AssertionError(f"case {i}: result={result_o}/{result_c}, error={err_o:#x}/{err_c:#x}, config DOL={obj_o.hex()} candidate={obj_c.hex()}")
  cases.append({"case":i,"argument":arg,"config_word_before":initial[4:8].hex(),"config_word_after":obj_o[4:8].hex()})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800C951C_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800C951C_candidates.cpp","research/func_800C951C_candidate.ld","tools/verify_func_800C951C.py")},"dependencies":["func_800C78A8 at 0x800C78A8 (verified DOL helper)"],"scope":"256 DOL comparisons across error-output pointer values, arbitrary argument/config bytes, and preexisting error values; full config memory, cleared error global, untouched output word, result, stack/SDA and callee-saved GPRs checked."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"function":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
