"""Verify EXI channel status-bit updates with deterministic MMIO fixtures."""
import hashlib,itertools,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR

NAME,ADDRESS="func_8008F620",0x8008F620
MMIO=0xCC000000
CASES=[(channel,status,*flags) for channel,status in ((0,0),(1,0xFFFFFFFF),(2,0x80000F0F),(3,0x12345678)) for flags in itertools.product((0,1),repeat=3)]

def build():
    zig,linker=load_default_tools();env=os.environ.copy()
    for key,folder in (("ZIG_GLOBAL_CACHE_DIR","8f620-global"),("ZIG_LOCAL_CACHE_DIR","8f620-local")):
        path=ROOT/"build"/folder;path.mkdir(parents=True,exist_ok=True);env[key]=str(path)
    src=ROOT/"research/func_8008F620_candidates.cpp";obj=ROOT/"build/research/func_8008F620.o";elf=ROOT/"build/research/func_8008F620.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/func_8008F620.ld"),"--gc-sections",f"-u{NAME}",str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def run(dol,elf,candidate,case):
    channel,value,*flags=case;m=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
    c.mem_map(MMIO,0x10000);address=0xCC006800+channel*0x14
    c.mem_write(address,value.to_bytes(4,"big"));before=bytes(c.mem_read(MMIO,0x10000))
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
    result=m.call(NAME,channel,*flags);after=bytes(c.mem_read(MMIO,0x10000))
    return result,after,c.reg_read(UC_PPC_REG_1),before

def main():
    elf,dol=build(),Dol(ROOT/"baserom.dol")
    for case in CASES:
        original=run(dol,elf,False,case);candidate=run(dol,elf,True,case)
        if original!=candidate:raise SystemExit(f"input={case}: return, MMIO map, or stack differs")
        channel,status,*flags=case;updated=int.from_bytes(candidate[1][0x6800+channel*0x14:0x6804+channel*0x14],"big")
        expected=(status&0x7F5)|(2 if flags[0] else 0)|(8 if flags[1] else 0)|(0x800 if flags[2] else 0)
        if candidate[0]!=status or updated!=expected:raise SystemExit(f"unexpected status result for {case}: {candidate[0]:#x}/{updated:#x}")
    tracked=["research/func_8008F620_candidates.cpp","research/func_8008F620.ld","tools/verify_func_8008F620.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},
      "comparison":"all 32 channel/status/flag combinations preserved the original return value and changed only the selected EXI status register as in the DOL",
      "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_8008F620.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_8008F620.elf").read_bytes()).hexdigest()}
    (ROOT/"build/research/func-8008F620-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL/MMIO comparisons for {NAME}")

if __name__=="__main__":main()
