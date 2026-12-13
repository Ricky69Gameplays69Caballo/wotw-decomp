"""Differentially validate strcmp against the pristine DOL."""
import hashlib, json, os, random, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "strcmp", 0x80082A2C, 0x81600000
zig, linker = load_default_tools()
env = os.environ.copy()
for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-strcmp-global"), ("ZIG_LOCAL_CACHE_DIR", "experiment-strcmp-local")):
    cache = ROOT / "build" / name
    cache.mkdir(parents=True, exist_ok=True)
    env[key] = str(cache)
obj, elf = ROOT / "build/research/strcmp.o", ROOT / "build/research/strcmp.elf"
subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-fno-builtin", "-nostdlib", "-c", str(ROOT / "research/strcmp_candidates.cpp"), "-o", str(obj)], cwd=ROOT, env=env, check=True)
subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/strcmp_test.ld"), "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
dol = Dol(ROOT / "baserom.dol")
rng = random.Random(0x82A2C)
cases = 0
for a in range(4):
  for b in range(4):
    for _ in range(128):
      n, m = rng.randrange(0, 40), rng.randrange(0, 40)
      left = bytes(rng.randrange(1, 256) for _ in range(n))
      right = bytes(rng.randrange(1, 256) for _ in range(m))
      if rng.randrange(2):
        common = min(n, m, rng.randrange(0, min(n, m)+1))
        right = left[:common] + right[common:]
      init = bytearray(b"\xCD" * 256)
      init[16+a:16+a+n+1] = left + b"\0"
      init[128+b:128+b+m+1] = right + b"\0"
      out = []
      for candidate in (False, True):
        machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, **({"elf": elf} if candidate else {}))
        machine.cpu.mem_write(BUFFER, bytes(init))
        out.append(machine.call(NAME, BUFFER+16+a, BUFFER+128+b))
      cases += 1
      if out[0] != out[1]:
        print(json.dumps({"status":"failed","case":cases,"original":out[0],"candidate":out[1]})); raise SystemExit(1)
tracked = [ROOT/"research/strcmp_candidates.cpp", ROOT/"research/strcmp_test.ld", ROOT/"tools/experiment_strcmp.py"]
report = {"status":"passed","suite":NAME,"cases":cases,"calls_compared":{NAME:cases},"per_function_addresses":{NAME:ADDRESS},"comparison":"integer return across aligned and unaligned random byte strings including high bytes","source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/strcmp.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
(ROOT/"build/research/strcmp-verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"status":"passed","cases":cases,"report":"build/research/strcmp-verification.json"}))
