"""Verify both 64-bit shift entries in the compiler helper span."""
import hashlib, json, os, random, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_4

ENTRIES={"func_80086BF0":0x80086BF0,"func_80086C30":0x80086C30}
zig,linker=load_default_tools(); env=os.environ.copy()
for key,name in (("ZIG_GLOBAL_CACHE_DIR","experiment-86bf0-global"),("ZIG_LOCAL_CACHE_DIR","experiment-86bf0-local")):
    cache=ROOT/"build"/name; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
obj,elf=ROOT/"build/research/func_80086BF0.o",ROOT/"build/research/func_80086BF0.elf"
subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-fno-builtin","-nostdlib","-c",str(ROOT/"research/func_80086BF0_candidates.cpp"),"-o",str(obj)],cwd=ROOT,env=env,check=True)
subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/func_80086BF0_test.ld"),"-u","func_80086BF0","-u","func_80086C30",str(obj),"-o",str(elf)],cwd=ROOT,check=True)
dol,rng=Dol(ROOT/"baserom.dol"),random.Random(0x86BF0)
cases=[]; vals=[0,1,0xFFFFFFFF,0x80000000,0x7FFFFFFF,0x12345678,0x87654321]
for entry in ENTRIES:
  for hi in vals:
    for lo in vals:
      for shift in range(65): cases.append((entry,hi,lo,shift))
  for _ in range(512): cases.append((entry,rng.getrandbits(32),rng.getrandbits(32),rng.randrange(0,64)))
for index,(entry,hi,lo,shift) in enumerate(cases):
  outputs=[]
  for candidate in (False,True):
    machine=PowerPCMachine(dol,{entry:(ENTRIES[entry],"gpr")},**({"elf":elf} if candidate else {}))
    machine.call(entry,hi,lo,shift)
    outputs.append((machine.cpu.reg_read(UC_PPC_REG_3),machine.cpu.reg_read(UC_PPC_REG_4)))
  if outputs[0]!=outputs[1]:
    print(json.dumps({"status":"failed","case":index,"entry":entry,"high":hi,"low":lo,"shift":shift,"original":outputs[0],"candidate":outputs[1]})); raise SystemExit(1)
tracked=[ROOT/"research/func_80086BF0_candidates.cpp",ROOT/"research/func_80086BF0_test.ld",ROOT/"tools/experiment_func_80086BF0.py"]
report={"status":"passed","suite":"func_80086BF0","cases":len(cases),"calls_compared":{name:sum(1 for c in cases if c[0]==name) for name in ENTRIES},"per_function_addresses":ENTRIES,"comparison":"both 32-bit return registers for unsigned left-shift and signed right-shift entries, boundary shifts 0..64 plus randomized valid shifts","source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_80086BF0.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
(ROOT/"build/research/func-80086BF0-verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"status":"passed","cases":len(cases),"per_entry":report["calls_compared"],"report":"build/research/func-80086BF0-verification.json"}))
