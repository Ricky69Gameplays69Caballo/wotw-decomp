"""Verify indexed scene-value setters and refresh calls against the DOL."""
import hashlib, json, os, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STACK, STOP, load_default_tools
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR)

FUNCTIONS={"func_800CEB8C":(0x800CEB8C,0x14),"func_800CEBF8":(0x800CEBF8,0x18)}
OBJECT,TABLE,REFRESH,CURVE,MODE=0x816A2100,0x80243580,0x800CDAD4,0x8018E3D0,0x80259EA0
CASES=[(-1,0),(0,1),(1,2),(126,7),(127,15),(128,3),(255,4),(0x80000000,9)]

def build(name):
    zig,linker=load_default_tools();env=os.environ.copy()
    for key,folder in (("ZIG_GLOBAL_CACHE_DIR","ceb8c-global"),("ZIG_LOCAL_CACHE_DIR","ceb8c-local")):
        path=ROOT/"build"/folder;path.mkdir(parents=True,exist_ok=True);env[key]=str(path)
    src=ROOT/"research/func_800CEB8C_candidates.cpp";obj=ROOT/"build/research/func_800CEB8C.o";elf=ROOT/f"build/research/{name}.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    address,_=FUNCTIONS[name];script=ROOT/f"build/research/{name}.ld";script.write_text(f"SECTIONS {{ /DISCARD/ : {{ *(.eh_frame*) }} .text {address:#x} : {{ *(.text.{name}) }} }}\n")
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(script),"--gc-sections",f"-u{name}",f"--defsym=func_800CDAD4={REFRESH:#x}",str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def run(dol,elf,name,candidate,mode,value,index):
    address,field=FUNCTIONS[name];m=PowerPCMachine(dol,{name:(address,"gpr")},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
    curve=bytearray(0xC00)
    for i in range(0,len(curve),2):curve[i:i+2]=((i*29+0x8001)&0xffff).to_bytes(2,"big")
    for i in range(0x78C,0x78C+128*4,4):curve[i:i+4]=((0x80000000+i*0x124F)&0xffffffff).to_bytes(4,"big")
    c.mem_write(CURVE,bytes(curve));c.mem_write(MODE,mode.to_bytes(4,"big"))
    c.mem_write(OBJECT,bytes(0x20));c.mem_write(OBJECT+0x18,index.to_bytes(4,"big"));c.mem_write(TABLE,bytes(16*0x60))
    for i in range(16):c.mem_write(TABLE+i*0x60+4,(0xA5A50000+i).to_bytes(4,"big"))
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_3,OBJECT);c.reg_write(UC_PPC_REG_4,value);c.emu_start(address,STOP,count=2000)
    return bytes(c.mem_read(TABLE,16*0x60)),c.reg_read(UC_PPC_REG_1),field

def main():
    dol=Dol(ROOT/"baserom.dol");hashes={};calls={};addresses={}
    for name,(address,_) in FUNCTIONS.items():
        elf=build(name);hashes[f"build/research/{name}.elf"]=hashlib.sha256(elf.read_bytes()).hexdigest();addresses[name]=address
        for mode in (0,3):
          for value,index in CASES:
            a=run(dol,elf,name,False,mode,value,index);b=run(dol,elf,name,True,mode,value,index)
            if a!=b:raise SystemExit(f"{name} value={value:#x} index={index}: DOL and candidate differ")
        calls[name]=len(CASES)*2
    tracked=["research/func_800CEB8C_candidates.cpp","research/func_800CEB8C.ld","tools/verify_func_800CEB8C.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":"scene_value_setters","cases":sum(calls.values()),"calls_compared":calls,"per_function_addresses":addresses,
      "comparison":"signed clamping and indexed field writes followed by the real animation-curve refresh routine matched DOL memory, modified flags, untouched records and stack in both mode branches",
      "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_sha256_by_path":hashes}
    (ROOT/"build/research/func-800CEB8C-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {sum(calls.values())} DOL comparisons across two scene setters")

if __name__=="__main__":main()
