"""Verify EXI lock acquisition, availability probes and interrupt side effects."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_6,
    UC_PPC_REG_5,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME,ADDRESS="func_8008F98C",0x8008F98C
PROBE,QUERY,DISABLE,RESTORE,SETRSM,UNMASK=0x8008F6E4,0x80090524,0x8008B060,0x8008B088,0x8008F620,0x8008B4B0
TABLE=0x801EE120
CASES=[
 (0,0,0,0,[0]),
 (1,0,0,1,[1]),
 (0,1,8,0,[0]),
 (0,1,0,1,[0,0]),
 (1,1,0,1,[1,0]),
 (1,1,0,1,[1,1]),
 (0,1,0,1,[0,1]),
 (1,1,8,0,[1]),
]

def build():
    zig,linker=load_default_tools();env=os.environ.copy()
    for key,folder in (("ZIG_GLOBAL_CACHE_DIR","8f98c-global"),("ZIG_LOCAL_CACHE_DIR","8f98c-local")):
        path=ROOT/"build"/folder;path.mkdir(parents=True,exist_ok=True);env[key]=str(path)
    src=ROOT/"research/func_8008F98C_candidates.cpp";obj=ROOT/"build/research/func_8008F98C.o";elf=ROOT/"build/research/func_8008F98C.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    defs=[f"--defsym=func_8008F6E4={PROBE:#x}",f"--defsym=func_80090524={QUERY:#x}",f"--defsym=OSDisableInterrupts={DISABLE:#x}",f"--defsym=OSRestoreInterrupts={RESTORE:#x}",f"--defsym=func_8008F620={SETRSM:#x}",f"--defsym=__OSUnmaskInterrupts={UNMASK:#x}"]
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/func_8008F98C.ld"),"--gc-sections",f"-u{NAME}",*defs,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def run(dol,elf,candidate,case):
    channel,has_lock,flags,callback,probes=case;m=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
    c.mem_write(TABLE,bytes(8*0x40));device=TABLE+channel*0x40
    c.mem_write(device+0x20,(1 if has_lock else 0).to_bytes(4,"big"));c.mem_write(device+0x0C,flags.to_bytes(4,"big"));c.mem_write(device+8,(0x12345678).to_bytes(4,"big"))
    probe_i=0;irq_i=0;calls=[]
    def hook(uc,pc,size,user):
        nonlocal probe_i,irq_i
        if pc==PROBE:
            value=probes[min(probe_i,len(probes)-1)];probe_i+=1;calls.append(("probe",uc.reg_read(UC_PPC_REG_3),value));uc.reg_write(UC_PPC_REG_3,value);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc==QUERY:
            ptr=uc.reg_read(UC_PPC_REG_5);valid=STACK<=ptr<STOP-4;calls.append(("query",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),valid))
            if valid:uc.mem_write(ptr,(0xCAFEBABE).to_bytes(4,"big"))
            uc.reg_write(UC_PPC_REG_3,1);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc==DISABLE:
            irq_i+=1;state=irq_i;calls.append(("disable",state));uc.reg_write(UC_PPC_REG_3,state);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc==RESTORE:
            calls.append(("restore",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc==SETRSM:
            calls.append(("set-mask",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),uc.reg_read(UC_PPC_REG_5),uc.reg_read(UC_PPC_REG_6)));uc.reg_write(UC_PPC_REG_3,0);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc==UNMASK:
            calls.append(("unmask",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,hook)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
    result=m.call(NAME,channel,callback)
    return result,calls,bytes(c.mem_read(TABLE,8*0x40)),c.reg_read(UC_PPC_REG_1)

def main():
    elf,dol=build(),Dol(ROOT/"baserom.dol")
    for case in CASES:
        original=run(dol,elf,False,case);candidate=run(dol,elf,True,case)
        if original!=candidate:raise SystemExit(f"input={case}: DOL and C result/calls/table/stack differ")
    tracked=["research/func_8008F98C_candidates.cpp","research/func_8008F98C.ld","tools/verify_func_8008F98C.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},
      "comparison":"initial probe/query paths, missing lock, busy state, failed second probe, successful callback setup, per-channel interrupt masks and lock state matched across eight scenarios",
      "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_8008F98C.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_8008F98C.elf").read_bytes()).hexdigest()}
    (ROOT/"build/research/func-8008F98C-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__=="__main__":main()
