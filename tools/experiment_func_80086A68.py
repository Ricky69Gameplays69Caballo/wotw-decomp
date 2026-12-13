"""Differentially verify the bounded byte search against the original DOL."""
import hashlib, json, os, random, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "func_80086A68", 0x80086A68, 0x81600000
zig,linker=load_default_tools(); env=os.environ.copy()
for key,name in (("ZIG_GLOBAL_CACHE_DIR","experiment-86a68-global"),("ZIG_LOCAL_CACHE_DIR","experiment-86a68-local")):
    cache=ROOT/"build"/name; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
obj,elf=ROOT/"build/research/func_80086A68.o",ROOT/"build/research/func_80086A68.elf"
subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-fno-builtin","-nostdlib","-c",str(ROOT/"research/func_80086A68_candidates.cpp"),"-o",str(obj)],cwd=ROOT,env=env,check=True)
subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/func_80086A68_test.ld"),"-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
dol,rng=Dol(ROOT/"baserom.dol"),random.Random(0x86A68); cases=[]
for align in range(4):
  for length in range(129):
    for present in (False,True):
      data=bytearray(rng.randrange(0,256) for _ in range(160)); target=rng.randrange(0,256)
      if present and length: data[rng.randrange(length)]=target
      cases.append((align,length,target,bytes(data)))
for _ in range(512):
  align=rng.randrange(4); length=rng.randrange(0,160); target=rng.randrange(0,256)
  data=bytes(rng.randrange(0,256) for _ in range(160)); cases.append((align,length,target,data))
for index,(align,length,target,data) in enumerate(cases):
  initial=bytearray(b"\xCD"*256); initial[32+align:32+align+len(data)]=data
  outputs=[]
  for candidate in (False,True):
    machine=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},**({"elf":elf} if candidate else {})); machine.cpu.mem_write(BUFFER,bytes(initial))
    outputs.append(machine.call(NAME,BUFFER+32+align,target,length))
  expected=BUFFER+32+align+data[:length].find(bytes([target])) if data[:length].find(bytes([target]))>=0 else 0
  if outputs[0]!=outputs[1] or outputs[0]!=expected:
    print(json.dumps({"status":"failed","case":index,"align":align,"length":length,"target":target,"original":outputs[0],"candidate":outputs[1],"expected":expected})); raise SystemExit(1)
tracked=[ROOT/"research/func_80086A68_candidates.cpp",ROOT/"research/func_80086A68_test.ld",ROOT/"tools/experiment_func_80086A68.py"]
report={"status":"passed","suite":NAME,"cases":len(cases),"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"comparison":"returned pointer across aligned buffers, lengths 0..128, present/absent bytes and randomized data including all byte values","source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_80086A68.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
(ROOT/"build/research/func-80086A68-verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"status":"passed","cases":len(cases),"report":"build/research/func-80086A68-verification.json"}))
