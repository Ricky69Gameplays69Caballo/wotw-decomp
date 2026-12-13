"""Differentially verify the unsigned 64-bit right-shift helper."""
import hashlib, json, os, random, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_4

NAME, ADDRESS, BUFFER = "func_800871F4", 0x800871F4, 0x81600000
zig, linker = load_default_tools()
env = os.environ.copy()
for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-871f4-global"), ("ZIG_LOCAL_CACHE_DIR", "experiment-871f4-local")):
    cache = ROOT / "build" / name
    cache.mkdir(parents=True, exist_ok=True)
    env[key] = str(cache)
obj, elf = ROOT / "build/research/func_800871F4.o", ROOT / "build/research/func_800871F4.elf"
subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-fno-builtin", "-nostdlib", "-c", str(ROOT / "research/func_800871F4_candidates.cpp"), "-o", str(obj)], cwd=ROOT, env=env, check=True)
subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800871F4_test.ld"), "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
dol, rng, cases = Dol(ROOT / "baserom.dol"), random.Random(0x871F4), []
values=[0,1,0xFFFFFFFF,0x80000000,0x7FFFFFFF,0x12345678,0x87654321]
for high in values:
  for low in values:
    for shift in range(65): cases.append((high,low,shift))
for _ in range(512): cases.append((rng.getrandbits(32),rng.getrandbits(32),rng.randrange(0,64)))
for index,(high,low,shift) in enumerate(cases):
  results=[]
  for candidate in (False,True):
    machine=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},**({"elf":elf} if candidate else {}))
    machine.cpu.reg_write(UC_PPC_REG_4,0)
    machine.call(NAME,high,low,shift)
    results.append((machine.cpu.reg_read(UC_PPC_REG_3),machine.cpu.reg_read(UC_PPC_REG_4)))
  if results[0]!=results[1]:
    print(json.dumps({"status":"failed","case":index,"high":high,"low":low,"shift":shift,"original":results[0],"candidate":results[1]})); raise SystemExit(1)
tracked=[ROOT/"research/func_800871F4_candidates.cpp",ROOT/"research/func_800871F4_test.ld",ROOT/"tools/experiment_func_800871F4.py"]
report={"status":"passed","suite":NAME,"cases":len(cases),"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"comparison":"both 32-bit return registers across boundary shifts 0..64 and 512 deterministic randomized shifts in the valid 0..63 range","source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_800871F4.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
(ROOT/"build/research/func-800871F4-verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"status":"passed","cases":len(cases),"report":"build/research/func-800871F4-verification.json"}))
