"""Differentially verify the scene animation curve refresh routine."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR

NAME,ADDRESS="func_800CDAD4",0x800CDAD4
CURVE,MODE,RECORD=0x8018E3D0,0x80259EA0,0x816A2200
CASES=[(3,0,0),(3,1,126),(3,64,127),(3,127,64),(0,0,127),(0xFFFFFFFF,1,1),(2,64,64),(4,127,0)]

def build():
    zig,linker=load_default_tools();env=os.environ.copy()
    for key,folder in (("ZIG_GLOBAL_CACHE_DIR","cdad4-global"),("ZIG_LOCAL_CACHE_DIR","cdad4-local")):
        path=ROOT/"build"/folder;path.mkdir(parents=True,exist_ok=True);env[key]=str(path)
    src=ROOT/"research/func_800CDAD4_candidates.cpp";obj=ROOT/"build/research/func_800CDAD4.o";elf=ROOT/"build/research/func_800CDAD4.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/func_800CDAD4.ld"),"--gc-sections",f"-u{NAME}",str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def run(dol,elf,candidate,mode,first,second):
    m=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
    curve=bytearray(0xC00)
    for i in range(0, len(curve), 2): curve[i:i+2]=((i*29+0x8001)&0xffff).to_bytes(2,"big")
    for i in range(0x78C,0x78C+128*4,4):curve[i:i+4]=((0x80000000+(i*0x124F))&0xffffffff).to_bytes(4,"big")
    c.mem_write(CURVE,bytes(curve));c.mem_write(MODE,mode.to_bytes(4,"big"));c.mem_write(RECORD,bytes(0x60))
    c.mem_write(RECORD+0x14,first.to_bytes(4,"big"));c.mem_write(RECORD+0x18,second.to_bytes(4,"big"))
    original=bytes(c.mem_read(RECORD,0x60))
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0);c.reg_write(UC_PPC_REG_3,RECORD)
    c.emu_start(ADDRESS,STOP,count=2000)
    return bytes(c.mem_read(RECORD,0x60)),c.reg_read(UC_PPC_REG_1),original

def main():
    elf,dol=build(),Dol(ROOT/"baserom.dol")
    for case in CASES:
        o=run(dol,elf,False,*case);c=run(dol,elf,True,*case)
        if o[:2]!=c[:2]:raise SystemExit(f"mode/indices={case}: refreshed record or stack differs")
        # Confirm the implementation changes only the six animation fields for mode 3,
        # and only four fields otherwise; untouched bytes must remain exactly as before.
        touched={byte for field in range(0x20,0x38 if case[0]==3 else 0x30,4) for byte in range(field,field+4)}
        for i,(a,b) in enumerate(zip(o[2],o[0])):
            if i not in touched and a!=b:raise SystemExit(f"unexpected write at record+{i:#x} for {case}")
    tracked=["research/func_800CDAD4_candidates.cpp","research/func_800CDAD4.ld","tools/verify_func_800CDAD4.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},
      "comparison":"both curve formats, reverse-indexed samples, signed halfword extension, updated fields, untouched bytes and restored stack matched the DOL",
      "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_800CDAD4.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_800CDAD4.elf").read_bytes()).hexdigest()}
    (ROOT/"build/research/func-800CDAD4-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__=="__main__":main()
