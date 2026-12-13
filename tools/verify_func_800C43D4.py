"""Differentially verify func_800C43D4 against the pristine DOL."""
import hashlib,json,os,random,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK,STOP
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC

NAME="func_800C43D4";ADDRESS=0x800C43D4;CANDIDATE=0x81000000
SDA_BASE=0x802613A0;ENABLED=0x80259730;FIRST_SLOT=0x80209220;REPORT=ROOT/"build/research/func-800c43d4-verification.json"
SOURCE=ROOT/"research/func_800C43D4_candidates.cpp";LINKER_SCRIPT=ROOT/"research/func_800C43D4_candidate.ld"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(machine):
    cpu=machine.cpu
    for i in range(32):cpu.reg_write(UC_PPC_REG_0+i,0)
    cpu.reg_write(UC_PPC_REG_1,STACK);cpu.reg_write(UC_PPC_REG_LR,STOP);cpu.reg_write(UC_PPC_REG_MSR,0x2000);cpu.reg_write(UC_PPC_REG_13,SDA_BASE)
    cpu.emu_start(machine.symbols[NAME],STOP,count=1000)
    if cpu.reg_read(UC_PPC_REG_PC)!=STOP:raise RuntimeError("routine did not return")
    if cpu.reg_read(UC_PPC_REG_1)!=STACK or cpu.reg_read(UC_PPC_REG_13)!=SDA_BASE:raise AssertionError("stack or SDA register was not preserved")
    return cpu.reg_read(UC_PPC_REG_3)
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
    zig,linker=load_default_tools();obj=ROOT/"build/research/func_800C43D4_candidates.o";elf=ROOT/"build/research/func_800C43D4_candidates.elf";env=os.environ.copy()
    for k,n in (("ZIG_GLOBAL_CACHE_DIR","func-800c43d4-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800c43d4-zig-local")):
        q=ROOT/"build"/n;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    dol=Dol(ROOT/"baserom.dol");functions={NAME:(ADDRESS,"gpr")};orig=PowerPCMachine(dol,functions);cand=PowerPCMachine(dol,functions,elf=elf);rng=random.Random(0xC43D4);cases=[]
    for i in range(128):
        flag=(0 if i%2==0 else rng.getrandbits(32));slot=rng.getrandbits(32)
        for m in (orig,cand):m.cpu.mem_write(ENABLED,flag.to_bytes(4,"big"));m.cpu.mem_write(FIRST_SLOT,slot.to_bytes(4,"big"))
        actual=invoke(orig);expected=invoke(cand)
        if actual!=expected:raise AssertionError(f"case {i}: enable={flag:#x}, slot={slot:#x}, DOL={actual}, candidate={expected}")
        cases.append({"enable":flag,"slot":slot,"result":actual})
    report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800C43D4_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800C43D4_candidates.cpp","research/func_800C43D4_candidate.ld","tools/verify_func_800C43D4.py")},"scope":"Full return-value differential over 128 enable/slot combinations. SDA base is initialized to the DOL's linked small-data base; stack and SDA preservation are checked."}
    REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"function":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
