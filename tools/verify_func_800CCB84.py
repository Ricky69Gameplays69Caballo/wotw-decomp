"""Differentially verify the interrupt-protected menu field update."""
import hashlib,json,os,random,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK
from unicorn.ppc_const import UC_PPC_REG_1,UC_PPC_REG_MSR

NAME="func_800CCB84";ADDRESS=0x800CCB84;OBJECT=0x81610000
REPORT=ROOT/"build/research/func-800ccb84-verification.json";SOURCE=ROOT/"research/func_800CCB84_candidates.cpp";LINKER_SCRIPT=ROOT/"research/func_800CCB84_candidate.ld"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
 zig,linker=load_default_tools();obj=ROOT/"build/research/func_800CCB84_candidates.o";elf=ROOT/"build/research/func_800CCB84_candidates.elf";env=os.environ.copy()
 for k,n in (("ZIG_GLOBAL_CACHE_DIR","func-800ccb84-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800ccb84-zig-local")):
  q=ROOT/"build"/n;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
 dol=Dol(ROOT/"baserom.dol");functions={NAME:(ADDRESS,None)};orig=PowerPCMachine(dol,functions);cand=PowerPCMachine(dol,functions,elf=elf);rng=random.Random(0xCCB84);cases=[]
 for i in range(256):
  initial=bytes(rng.randrange(256) for _ in range(0x200));selection=rng.getrandbits(32)
  orig.cpu.mem_write(OBJECT,initial);cand.cpu.mem_write(OBJECT,initial)
  orig.cpu.reg_write(UC_PPC_REG_MSR,0x2000);cand.cpu.reg_write(UC_PPC_REG_MSR,0x2000)
  orig.call(NAME,OBJECT,selection);cand.call(NAME,OBJECT,selection)
  old=bytes(orig.cpu.mem_read(OBJECT,len(initial)));new=bytes(cand.cpu.mem_read(OBJECT,len(initial)))
  if old!=new:
   off=next(j for j,(a,b) in enumerate(zip(old,new)) if a!=b);raise AssertionError(f"case {i}, first mismatch +{off:#x}: DOL={old[off:off+8].hex()} candidate={new[off:off+8].hex()}")
  for m in (orig,cand):
   if m.cpu.reg_read(UC_PPC_REG_1)!=STACK:raise AssertionError(f"case {i}: stack not restored")
  if orig.cpu.reg_read(UC_PPC_REG_MSR)!=cand.cpu.reg_read(UC_PPC_REG_MSR):raise AssertionError(f"case {i}: interrupt state differs")
  cases.append({"case":i,"selection":selection,"field":old[0x148:0x14a].hex(),"flags":old[0x1c:0x20].hex()})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800CCB84_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800CCB84_candidates.cpp","research/func_800CCB84_candidate.ld","tools/verify_func_800CCB84.py")},"dependencies":["OSDisableInterrupts at 0x8008B060","OSRestoreInterrupts at 0x8008B088"],"scope":"256 deterministic DOL comparisons over the full 0x200-byte record and selection truncation/flag update; the two verified OS interrupt routines execute in both runs; stack and restored MSR are compared."}
 REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"function":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
