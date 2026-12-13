"""Verify EXI readiness and timeout-state classification against the DOL."""
import hashlib,itertools,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,
    UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME,ADDRESS="func_8008F8D8",0x8008F8D8
PROBE,QUERY,TABLE,TIMEOUT=0x8008F6E4,0x80090524,0x801EE120,0x800030C0
CASES=[(channel,ready,callback,query,timeout) for channel in (0,1,2) for ready,callback,query,timeout in itertools.product((0,1),repeat=4)]

def build():
    zig,linker=load_default_tools();env=os.environ.copy()
    for key,folder in (("ZIG_GLOBAL_CACHE_DIR","8f8d8-global"),("ZIG_LOCAL_CACHE_DIR","8f8d8-local")):
        path=ROOT/"build"/folder;path.mkdir(parents=True,exist_ok=True);env[key]=str(path)
    sources=[ROOT/"research/EXIProbe_candidates.cpp",ROOT/"research/func_8008F8D8_candidates.cpp"]
    objects=[]
    for src in sources:
        obj=ROOT/"build/research"/(src.stem+".o");objects.append(obj)
        subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    defs=[f"--defsym=func_8008F6E4={PROBE:#x}",f"--defsym=func_80090524={QUERY:#x}"]
    elf=ROOT/"build/research/func_8008F8D8.elf"
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/func_8008F8D8.ld"),"--gc-sections","-uEXIProbe",f"-u{NAME}",*defs,*map(str,objects),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def run(dol,elf,candidate,case):
    channel,ready,callback,query,timeout=case
    funcs={NAME:(ADDRESS,"gpr")};m=PowerPCMachine(dol,funcs,elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
    c.mem_write(TABLE,bytes(8*0x40));c.mem_write(TABLE+channel*0x40+0x20,callback.to_bytes(4,"big"));c.mem_write(TIMEOUT+channel*4,timeout.to_bytes(4,"big"));calls=[]
    def hook(uc,pc,size,user):
        if pc==PROBE:
            calls.append(("probe",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_3,ready);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc==QUERY:
            ptr=uc.reg_read(UC_PPC_REG_5);valid=STACK<=ptr<STOP-4
            calls.append(("query",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),valid))
            if valid:uc.mem_write(ptr,(0xCAFEBABE).to_bytes(4,"big"))
            uc.reg_write(UC_PPC_REG_3,query);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,hook)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
    result=m.call(NAME,channel)
    return result,calls,bytes(c.mem_read(TABLE,8*0x40)),c.reg_read(UC_PPC_REG_1)

def main():
    elf,dol=build(),Dol(ROOT/"baserom.dol")
    for case in CASES:
        original=run(dol,elf,False,case);candidate=run(dol,elf,True,case)
        if original!=candidate:raise SystemExit(f"input={case}: DOL and C result/call/memory/stack differ")
        _,ready,callback,query,timeout=case;expected=1 if ready and (callback or query) else (0 if timeout else 0xFFFFFFFF)
        if candidate[0]!=expected:raise SystemExit(f"wrong classified status for {case}: {candidate[0]}")
    tracked=["research/EXIProbe_candidates.cpp","research/EXIProbe.ld","research/func_8008F8D8_candidates.cpp","research/func_8008F8D8.ld","tools/verify_func_8008F8D8.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},
      "comparison":"probe readiness, occupied callback, device-query result and timeout age produced the same three-way status and call sequence as the DOL for 48 cases",
      "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_8008F8D8.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_8008F8D8.elf").read_bytes()).hexdigest()}
    (ROOT/"build/research/func-8008F8D8-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__=="__main__":main()
