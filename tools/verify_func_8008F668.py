"""Verify EXI callback replacement, callback routing and interrupt ordering."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,
    UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)

NAME,ADDRESS="func_8008F668",0x8008F668
DISABLE,RESTORE,ROUTE=0x8008B060,0x8008B088,0x8008EEF8
TABLE=0x801EE120
CASES=[(channel,state,0xA5000000+channel) for channel in (0,1,2,3) for state in (0,1)]

def build():
    zig,linker=load_default_tools();env=os.environ.copy()
    for key,folder in (("ZIG_GLOBAL_CACHE_DIR","8f668-global"),("ZIG_LOCAL_CACHE_DIR","8f668-local")):
        path=ROOT/"build"/folder;path.mkdir(parents=True,exist_ok=True);env[key]=str(path)
    src=ROOT/"research/func_8008F668_candidates.cpp";obj=ROOT/"build/research/func_8008F668.o";elf=ROOT/"build/research/func_8008F668.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    defs=[f"--defsym=OSDisableInterrupts={DISABLE:#x}",f"--defsym=OSRestoreInterrupts={RESTORE:#x}",f"--defsym=func_8008EEF8={ROUTE:#x}"]
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/func_8008F668.ld"),"--gc-sections",f"-u{NAME}",*defs,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def run(dol,elf,candidate,channel,interrupt_state,new_callback):
    m=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
    c.mem_write(TABLE,bytes(8*0x40))
    for i in range(8):c.mem_write(TABLE+i*0x40,(0x13570000+i).to_bytes(4,"big"))
    old=int.from_bytes(c.mem_read(TABLE+channel*0x40,4),"big");calls=[]
    def hook(uc,pc,size,user):
        if pc==DISABLE:
            calls.append(("disable",));uc.reg_write(UC_PPC_REG_3,interrupt_state);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc==ROUTE:
            calls.append(("route",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc==RESTORE:
            calls.append(("restore",uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,hook)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_3,channel);c.reg_write(UC_PPC_REG_4,new_callback);result=m.call(NAME,channel,new_callback)
    return old,result,bytes(c.mem_read(TABLE,8*0x40)),calls,c.reg_read(UC_PPC_REG_1)

def main():
    elf,dol=build(),Dol(ROOT/"baserom.dol")
    for channel,state,callback in CASES:
        o=run(dol,elf,False,channel,state,callback);c=run(dol,elf,True,channel,state,callback)
        if o!=c:raise SystemExit(f"channel={channel} irq={state}: DOL={o}, C={c}")
    tracked=["research/func_8008F668_candidates.cpp","research/func_8008F668.ld","tools/verify_func_8008F668.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},
      "comparison":"old and new callback values, channel-2 special routing, helper order, interrupt-state restoration and callback table neighbors matched the DOL",
      "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_8008F668.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_8008F668.elf").read_bytes()).hexdigest()}
    (ROOT/"build/research/func-8008F668-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__=="__main__":main()
