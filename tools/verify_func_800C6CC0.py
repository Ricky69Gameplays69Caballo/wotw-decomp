"""Verify paired audio completion notifications against the pristine DOL."""
import hashlib
import json
import os
import subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR

NAME, ADDRESS, CALLBACK = "func_800C6CC0", 0x800C6CC0, 0x800CCF84
REQUEST, OBJECT, HANDLE_BASE = 0x816A0000, 0x816A0100, 0x80204E20
CASES = [(0, 0, 0, 0, 0, 0), (1, 2, 5, 0x41000000, 0x72000000, 0),
         (1, 2, 5, 0x41000000, 0x72000000, 0x81701000),
         (1, 3, 7, 0xC3000000, 0x64000000, 0x81702000),
         (1, 1, 4, 0x99000000, 0x2A000000, 0x81703000)]

def build():
    zig, linker = load_default_tools(); env=os.environ.copy()
    for key,folder in (("ZIG_GLOBAL_CACHE_DIR","c6cc0-global"),("ZIG_LOCAL_CACHE_DIR","c6cc0-local")):
        p=ROOT/"build"/folder;p.mkdir(parents=True,exist_ok=True);env[key]=str(p)
    src=ROOT/"research/func_800C6CC0_candidates.cpp";obj=ROOT/"build/research/func_800C6CC0.o";elf=ROOT/"build/research/func_800C6CC0.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/func_800C6CC0.ld"),"--gc-sections","-u",NAME,f"--defsym=func_800CCF84={CALLBACK:#x}",str(obj),"-o",str(elf)],cwd=ROOT,check=True);return elf

def run(dol,elf,candidate,has_request,index1,index2,event1,event2,handle):
    m=PowerPCMachine(dol,{NAME:(ADDRESS,None)},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
    c.mem_write(REQUEST,(OBJECT if has_request else 0).to_bytes(4,"big"));c.mem_write(OBJECT,index1.to_bytes(4,"big")+index2.to_bytes(4,"big"))
    for i in range(16):c.mem_write(HANDLE_BASE+i*0x98,bytes(4))
    c.mem_write(HANDLE_BASE+index1*0x98,handle.to_bytes(4,"big"));c.mem_write(HANDLE_BASE+index2*0x98,(0x81704000 if handle else 0).to_bytes(4,"big"));c.mem_write(CALLBACK,bytes.fromhex("4e800020"))
    calls=[]
    def hook(uc,pc,size,user):
        if pc==CALLBACK:calls.append((uc.reg_read(UC_PPC_REG_3),bytes(uc.mem_read(uc.reg_read(UC_PPC_REG_4),6))))
    c.hook_add(UC_HOOK_CODE,hook)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_3,REQUEST);c.reg_write(UC_PPC_REG_4,event1);c.reg_write(UC_PPC_REG_5,event2);c.emu_start(m.symbols[NAME],STOP,count=3000)
    return calls,tuple(c.reg_read(UC_PPC_REG_0+r) for r in range(14,32)),c.reg_read(UC_PPC_REG_1)

def main():
    elf,dol=build(),Dol(ROOT/"baserom.dol")
    for case in CASES:
        original=run(dol,elf,False,*case);candidate=run(dol,elf,True,*case)
        if original!=candidate:raise SystemExit(f"case={case}: callback traces equal={original[0]==candidate[0]}, preserved state equal={original[1:]==candidate[1:]}")
    tracked=["research/func_800C6CC0_candidates.cpp","research/func_800C6CC0.ld","tools/verify_func_800C6CC0.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},"comparison":"both index-based handles and six-byte event payloads, callee-saved registers and stack matched over null, single-handle and paired-handle cases","source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_800C6CC0.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_800C6CC0.elf").read_bytes()).hexdigest()}
    (ROOT/"build/research/func-800C6CC0-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__=="__main__":main()
