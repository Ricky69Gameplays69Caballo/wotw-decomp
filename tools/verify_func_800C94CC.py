"""Differentially verify the front-end open/error-output wrapper."""
import hashlib,json,os,random,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK,STOP
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC

NAME="func_800C94CC";ADDRESS=0x800C94CC;HELPER=0x800C7888;SDA_BASE=0x802613A0;ERROR=0x80259F48;OUT=0x81610000;PATH=0x81611000
REPORT=ROOT/"build/research/func-800c94cc-verification.json";SOURCE=ROOT/"research/func_800C94CC_candidates.cpp";LINKER_SCRIPT=ROOT/"research/func_800C94CC_candidate.ld"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(m,result,error):
 c=m.cpu
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,SDA_BASE);c.reg_write(UC_PPC_REG_3,OUT);c.reg_write(UC_PPC_REG_4,PATH)
 seen=[]
 def hook(cpu,pc,size,user):
  if pc==HELPER:
   seen.append((cpu.reg_read(UC_PPC_REG_3),int.from_bytes(cpu.mem_read(ERROR,4),"big")))
   cpu.mem_write(ERROR,error.to_bytes(4,"big"));cpu.reg_write(UC_PPC_REG_3,result);cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))
 h=c.hook_add(UC_HOOK_CODE,hook,begin=HELPER,end=HELPER)
 try:c.emu_start(m.symbols[NAME],STOP,count=1000)
 finally:c.hook_del(h)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise RuntimeError("wrapper did not return")
 if c.reg_read(UC_PPC_REG_1)!=STACK or c.reg_read(UC_PPC_REG_13)!=SDA_BASE:raise AssertionError("stack/SDA not restored")
 if any(c.reg_read(UC_PPC_REG_0+i)!=0 for i in range(14,32)):raise AssertionError("callee-saved GPR changed")
 return c.reg_read(UC_PPC_REG_3),seen,int.from_bytes(c.mem_read(ERROR,4),"big"),bytes(c.mem_read(OUT,4))
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
 zig,linker=load_default_tools();obj=ROOT/"build/research/func_800C94CC_candidates.o";elf=ROOT/"build/research/func_800C94CC_candidates.elf";env=os.environ.copy()
 for k,n in (("ZIG_GLOBAL_CACHE_DIR","func-800c94cc-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800c94cc-zig-local")):
  q=ROOT/"build"/n;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
 dol=Dol(ROOT/"baserom.dol");functions={NAME:(ADDRESS,"gpr")};orig=PowerPCMachine(dol,functions);cand=PowerPCMachine(dol,functions,elf=elf);rng=random.Random(0xC94CC);cases=[]
 for i in range(256):
  result=(-1 if i%2==0 else rng.choice([0,1,2,0xfffffffe,rng.getrandbits(32)]));error=(0 if i%3==0 else rng.getrandbits(32));initial=rng.getrandbits(32)
  for m in (orig,cand):m.cpu.mem_write(OUT,initial.to_bytes(4,"big"))
  out_o,seen_o,err_o,mem_o=invoke(orig,result,error);out_c,seen_c,err_c,mem_c=invoke(cand,result,error)
  expected=[(PATH,0)]
  expected_out=error if (result & 0xffffffff)==0xffffffff and error!=0 else initial
  if (out_o,seen_o,err_o,mem_o)!=(out_c,seen_c,err_c,mem_c) or seen_o!=expected or out_o!=(result & 0xffffffff) or int.from_bytes(mem_o,"big")!=expected_out:raise AssertionError(f"case {i}: DOL={(out_o,seen_o,err_o,mem_o.hex())} candidate={(out_c,seen_c,err_c,mem_c.hex())} expected_out={expected_out:#x}")
  cases.append({"case":i,"result":result,"error":error,"initial_out":initial,"final_out":int.from_bytes(mem_o,"big")})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800C94CC_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800C94CC_candidates.cpp","research/func_800C94CC_candidate.ld","tools/verify_func_800C94CC.py")},"dependencies":["func_800C7888 at 0x800C7888 (intercepted; actual helper independently verified)"],"scope":"256 DOL cases compare helper call/path, cleared-before-call error global, result, final error global and four-byte output target; stack, SDA and callee-saved GPR state are checked. Helper is intercepted consistently."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"function":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
