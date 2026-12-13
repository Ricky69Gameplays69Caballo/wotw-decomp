"""Differentially verify the bounded, zero-padding copy routine."""
import hashlib, json, os, random, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "func_80082BC4", 0x80082BC4, 0x81600000
zig, linker = load_default_tools()
env = os.environ.copy()
for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-82bc4-global"), ("ZIG_LOCAL_CACHE_DIR", "experiment-82bc4-local")):
    cache = ROOT / "build" / name
    cache.mkdir(parents=True, exist_ok=True)
    env[key] = str(cache)
obj, elf = ROOT / "build/research/func_80082BC4.o", ROOT / "build/research/func_80082BC4.elf"
subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-fno-builtin", "-nostdlib", "-c", str(ROOT / "research/func_80082BC4_candidates.cpp"), "-o", str(obj)], cwd=ROOT, env=env, check=True)
subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_80082BC4_test.ld"), "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
dol, rng = Dol(ROOT / "baserom.dol"), random.Random(0x82BC4)
cases = 0
for source_align in range(4):
  for dest_align in range(4):
    for length in range(97):
      for terminator in (False, True):
        raw = bytearray(rng.randrange(1, 256) for _ in range(112))
        if terminator:
          raw[rng.randrange(0, len(raw))] = 0
        initial = bytearray(b"\xCD" * 640)
        source, dest = BUFFER + 320 + source_align, BUFFER + 32 + dest_align
        initial[320+source_align:320+source_align+len(raw)] = raw
        initial[32+dest_align:32+dest_align+128] = b"\xA5" * 128
        results = []
        for candidate in (False, True):
          machine = PowerPCMachine(dol, {NAME:(ADDRESS,"gpr")}, **({"elf":elf} if candidate else {}))
          machine.cpu.mem_write(BUFFER, bytes(initial))
          returned = machine.call(NAME, dest, source, length)
          results.append((returned, bytes(machine.cpu.mem_read(BUFFER, len(initial)))))
        cases += 1
        if results[0] != results[1]:
          print(json.dumps({"status":"failed","source_align":source_align,"dest_align":dest_align,"length":length,"terminated":terminator,"original_return":results[0][0],"candidate_return":results[1][0],"original_memory":results[0][1].hex(),"candidate_memory":results[1][1].hex()})); raise SystemExit(1)
tracked=[ROOT/"research/func_80082BC4_candidates.cpp",ROOT/"research/func_80082BC4_test.ld",ROOT/"tools/experiment_func_80082BC4.py"]
report={"status":"passed","suite":NAME,"cases":cases,"calls_compared":{NAME:cases},"per_function_addresses":{NAME:ADDRESS},"comparison":"return value and complete memory region over 16 alignments, lengths 0..96, zero termination and arbitrary bytes","source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_80082BC4.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
(ROOT/"build/research/func-80082BC4-verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"status":"passed","cases":cases,"report":"build/research/func-80082BC4-verification.json"}))
