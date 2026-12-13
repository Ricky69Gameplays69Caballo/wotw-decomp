"""Verify EXIProbe's readiness checks and device-query call against the DOL."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,
    UC_PPC_REG_5,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME,ADDRESS="EXIProbe",0x8008F858
PROBE,QUERY,TABLE=0x8008F6E4,0x80090524,0x801EE120
CASES=[(channel,ready,callback,query) for channel in (0,1,2,3) for ready,callback,query in ((0,0,1),(1,1,1),(1,0,0),(1,0,1))]

def build():
    zig,linker=load_default_tools();env=os.environ.copy()
    for key,folder in (("ZIG_GLOBAL_CACHE_DIR","exiprobe-global"),("ZIG_LOCAL_CACHE_DIR","exiprobe-local")):
        path=ROOT/"build"/folder;path.mkdir(parents=True,exist_ok=True);env[key]=str(path)
    src=ROOT/"research/EXIProbe_candidates.cpp";obj=ROOT/"build/research/EXIProbe.o";elf=ROOT/"build/research/EXIProbe.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    defs=[f"--defsym=func_8008F6E4={PROBE:#x}",f"--defsym=func_80090524={QUERY:#x}"]
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/EXIProbe.ld"),"--gc-sections",f"-u{NAME}",*defs,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def run(dol,elf,candidate,case):
    channel,ready,callback,query=case;m=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
    c.mem_write(TABLE,bytes(8*0x40));c.mem_write(TABLE+channel*0x40+0x20,callback.to_bytes(4,"big"));calls=[]
    def hook(uc,pc,size,user):
        if pc==PROBE:
            calls.append(("probe",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_3,ready);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc==QUERY:
            ptr=uc.reg_read(UC_PPC_REG_5)
            calls.append(("query",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),STACK<=ptr<STOP-4))
            if STACK<=ptr<STOP-4:uc.mem_write(ptr,(0xCAFEBABE).to_bytes(4,"big"))
            uc.reg_write(UC_PPC_REG_3,query);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,hook)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_3,channel);result=m.call(NAME,channel)
    return result,calls,bytes(c.mem_read(TABLE,8*0x40)),c.reg_read(UC_PPC_REG_1)

def main():
    elf,dol=build(),Dol(ROOT/"baserom.dol")
    for case in CASES:
        original=run(dol,elf,False,case);candidate=run(dol,elf,True,case)
        if original!=candidate:raise SystemExit(f"input={case}: DOL={original}, C={candidate}")
        _,ready,callback,query=case;expected=1 if ready and (callback or query) else 0
        if candidate[0]!=expected:raise SystemExit(f"wrong result for {case}: {candidate[0]}")
    tracked=["research/EXIProbe_candidates.cpp","research/EXIProbe.ld","tools/verify_EXIProbe.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},
      "comparison":"readiness, callback-occupied short circuit, query arguments/result, untouched callback table and stack matched across all channels",
      "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/EXIProbe.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/EXIProbe.elf").read_bytes()).hexdigest()}
    (ROOT/"build/research/EXIProbe-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for EXIProbe")

if __name__=="__main__":main()
