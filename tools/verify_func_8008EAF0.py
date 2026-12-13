"""Verify the intrusive-list membership test against the DOL."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR

NAME,ADDRESS="func_8008EAF0",0x8008EAF0
HEAD,NODE1,NODE2,OWNER=0x816A3000,0x816A4000,0x816A5000,0x816A6000
CASES=["empty","null_owner","self_first","self_second","different_end","different_then_null"]

def build():
    zig,linker=load_default_tools();env=os.environ.copy()
    for key,folder in (("ZIG_GLOBAL_CACHE_DIR","8eaf0-global"),("ZIG_LOCAL_CACHE_DIR","8eaf0-local")):
        path=ROOT/"build"/folder;path.mkdir(parents=True,exist_ok=True);env[key]=str(path)
    src=ROOT/"research/func_8008EAF0_candidates.cpp";obj=ROOT/"build/research/func_8008EAF0.o";elf=ROOT/"build/research/func_8008EAF0.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/func_8008EAF0.ld"),"--gc-sections",f"-u{NAME}",str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def run(dol,elf,candidate,case):
    m=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
    for a in (HEAD,NODE1,NODE2,OWNER):c.mem_write(a,bytes(0x310))
    c.mem_write(HEAD+0x2F0,(0 if case=="empty" else NODE1).to_bytes(4,"big"))
    if case=="null_owner":c.mem_write(NODE1+8,(0).to_bytes(4,"big"))
    elif case=="self_first":c.mem_write(NODE1+8,HEAD.to_bytes(4,"big"))
    elif case=="self_second":
        c.mem_write(NODE1+8,OWNER.to_bytes(4,"big"));c.mem_write(OWNER+0x2F0,NODE2.to_bytes(4,"big"));c.mem_write(NODE2+8,HEAD.to_bytes(4,"big"))
    elif case=="different_end":
        c.mem_write(NODE1+8,OWNER.to_bytes(4,"big"));c.mem_write(OWNER+0x2F0,(0).to_bytes(4,"big"))
    elif case=="different_then_null":
        c.mem_write(NODE1+8,OWNER.to_bytes(4,"big"));c.mem_write(OWNER+0x2F0,NODE2.to_bytes(4,"big"));c.mem_write(NODE2+8,(0).to_bytes(4,"big"))
    mem=[(a,bytes(c.mem_read(a,0x310))) for a in (HEAD,NODE1,NODE2,OWNER)]
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_3,HEAD);result=m.call(NAME,HEAD)
    return result,c.reg_read(UC_PPC_REG_1),mem==[(a,bytes(c.mem_read(a,0x310))) for a in (HEAD,NODE1,NODE2,OWNER)]

def main():
    elf,dol=build(),Dol(ROOT/"baserom.dol")
    for case in CASES:
        o=run(dol,elf,False,case);c=run(dol,elf,True,case)
        if o!=c:raise SystemExit(f"{case}: DOL={o}, C={c}")
    tracked=["research/func_8008EAF0_candidates.cpp","research/func_8008EAF0.ld","tools/verify_func_8008EAF0.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},
      "comparison":"empty, null-owner, direct-match, later-match and terminated nonmatching chains returned identical results without mutating list memory or stack",
      "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_8008EAF0.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_8008EAF0.elf").read_bytes()).hexdigest()}
    (ROOT/"build/research/func-8008EAF0-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__=="__main__":main()
