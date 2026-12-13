"""Differentially verify the complete 0x800CC820 record initializer."""
import hashlib, json, os, random, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STACK
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_3

NAME="func_800CC820"
ADDRESS=0x800CC820
OBJECT=0x81610000
REPORT=ROOT/"build/research/func-800cc820-verification.json"
SOURCE=ROOT/"research/func_800CC820_candidates.cpp"
LINKER_SCRIPT=ROOT/"research/func_800CC820_candidate.ld"

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
    zig,linker=load_default_tools();obj=ROOT/"build/research/func_800CC820_candidates.o";elf=ROOT/"build/research/func_800CC820_candidates.elf"
    env=os.environ.copy()
    for key,folder in (("ZIG_GLOBAL_CACHE_DIR","func-800cc820-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800cc820-zig-local")):
        cache=ROOT/"build"/folder;cache.mkdir(parents=True,exist_ok=True);env[key]=str(cache)
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    dol=Dol(ROOT/"baserom.dol");fns={NAME:(ADDRESS,None)}
    original=PowerPCMachine(dol,fns);candidate=PowerPCMachine(dol,fns,elf=elf)
    rng=random.Random(0xCC820)
    for case in range(128):
        initial=bytes(rng.randrange(256) for _ in range(0x220))
        original.cpu.mem_write(OBJECT,initial);candidate.cpu.mem_write(OBJECT,initial)
        original.call(NAME,OBJECT);candidate.call(NAME,OBJECT)
        old=bytes(original.cpu.mem_read(OBJECT,len(initial)));new=bytes(candidate.cpu.mem_read(OBJECT,len(initial)))
        if old!=new:
            off=next(i for i,(a,b) in enumerate(zip(old,new)) if a!=b)
            raise AssertionError(f"case {case}: object mismatch at +{off:#x}: DOL={old[off:off+8].hex()} candidate={new[off:off+8].hex()}")
        for machine in (original,candidate):
            if machine.cpu.reg_read(UC_PPC_REG_1)!=STACK or machine.cpu.reg_read(UC_PPC_REG_3)!=OBJECT:
                raise AssertionError(f"case {case}: ABI state mismatch")
    report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:128},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800CC820_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800CC820_candidates.cpp","research/func_800CC820_candidate.ld","tools/verify_func_800CC820.py")},"scope":"Full 0x200-byte caller-owned record comparison across 128 deterministic initial byte patterns, plus stack and pointer return-state checks. No external calls or dependencies."}
    REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":"passed","cases":128,"function":NAME,"report":str(REPORT)},indent=2))

if __name__=="__main__":main()
