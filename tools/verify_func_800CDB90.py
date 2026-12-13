"""Verify initialization of all 64 animation records against the DOL."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR

NAME,ADDRESS="func_800CDB90",0x800CDB90
TABLE,CURVE,MODE,GLOBAL_A,GLOBAL_B=0x80243580,0x8018E3D0,0x80259EA0,0x80259E98,0x80259E9C
INITIAL_MODES=(0,3,0xFFFFFFFF)

def build():
    zig,linker=load_default_tools();env=os.environ.copy()
    for key,folder in (("ZIG_GLOBAL_CACHE_DIR","cdb90-global"),("ZIG_LOCAL_CACHE_DIR","cdb90-local")):
        path=ROOT/"build"/folder;path.mkdir(parents=True,exist_ok=True);env[key]=str(path)
    src=ROOT/"research/func_800CDB90_candidates.cpp";obj=ROOT/"build/research/func_800CDB90.o";elf=ROOT/"build/research/func_800CDB90.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/func_800CDB90.ld"),"--gc-sections",f"-u{NAME}",f"--defsym=func_800CDAD4=0x800cdad4",str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def run(dol,elf,candidate,initial_mode):
    m=PowerPCMachine(dol,{NAME:(ADDRESS,None)},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
    curve=bytearray(0xC00)
    for i in range(0,len(curve),2):curve[i:i+2]=((i*29+0x8001)&0xffff).to_bytes(2,"big")
    for i in range(0x78C,0x78C+128*4,4):curve[i:i+4]=((0x80000000+i*0x124F)&0xffffffff).to_bytes(4,"big")
    c.mem_write(CURVE,bytes(curve));c.mem_write(TABLE,bytes(64*0x60));c.mem_write(MODE,initial_mode.to_bytes(4,"big"))
    c.mem_write(GLOBAL_A,(0x11223344).to_bytes(4,"big"));c.mem_write(GLOBAL_B,(0x55667788).to_bytes(4,"big"))
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_3,0);c.emu_start(ADDRESS,STOP,count=100000)
    return (bytes(c.mem_read(TABLE,64*0x60)),bytes(c.mem_read(GLOBAL_A,12)),c.reg_read(UC_PPC_REG_1))

def main():
    elf,dol=build(),Dol(ROOT/"baserom.dol")
    for mode in INITIAL_MODES:
        original=run(dol,elf,False,mode);candidate=run(dol,elf,True,mode)
        if original!=candidate:raise SystemExit(f"initial mode={mode:#x}: table/global state or stack differs")
    tracked=["research/func_800CDB90_candidates.cpp","research/func_800CDB90.ld","tools/verify_func_800CDB90.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(INITIAL_MODES),"calls_compared":{NAME:len(INITIAL_MODES)},"per_function_addresses":{NAME:ADDRESS},
      "comparison":"all 64 initialized records, animation-curve caches, mode globals and restored stack matched across both curve formats and nonstandard modes",
      "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_800CDB90.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_800CDB90.elf").read_bytes()).hexdigest()}
    (ROOT/"build/research/func-800CDB90-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(INITIAL_MODES)} DOL comparisons for {NAME} (64 records each)")

if __name__=="__main__":main()
