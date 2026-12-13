"""Differentially verify the pointer/string equality helper func_800C9BD8."""
import hashlib,json,os,random,subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,STACK
from unicorn.ppc_const import UC_PPC_REG_1

NAME="func_800C9BD8";ADDRESS=0x800C9BD8;REPORT=ROOT/"build/research/func-800c9bd8-verification.json"
SOURCE=ROOT/"research/func_800C9BD8_candidates.cpp";LINKER_SCRIPT=ROOT/"research/func_800C9BD8_candidate.ld"
SLOT_L=0x81610000;SLOT_R=0x81610004;STR_L=0x81611000;STR_R=0x81612000
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n',encoding="utf-8")
    zig,linker=load_default_tools();obj=ROOT/"build/research/func_800C9BD8_candidates.o";elf=ROOT/"build/research/func_800C9BD8_candidates.elf";env=os.environ.copy()
    for k,n in (("ZIG_GLOBAL_CACHE_DIR","func-800c9bd8-zig-global"),("ZIG_LOCAL_CACHE_DIR","func-800c9bd8-zig-local")):
        q=ROOT/"build"/n;q.mkdir(parents=True,exist_ok=True);env[k]=str(q)
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    dol=Dol(ROOT/"baserom.dol");functions={NAME:(ADDRESS,"gpr")};orig=PowerPCMachine(dol,functions);cand=PowerPCMachine(dol,functions,elf=elf);rng=random.Random(0xC9BD8);cases=[]
    for i in range(256):
        if i%8==0:
            left=right=STR_L; arg_l=arg_r=SLOT_L
        else:
            arg_l,arg_r=SLOT_L,SLOT_R
            if i%8==1:left=right=STR_L
            elif i%8==2:left=bytes([65+i%26,0]);right=left
            elif i%8==3:left=bytes([65+i%26,0]);right=bytes([65+i%26,0])
            elif i%8==4:left=bytes([65+i%26,0]);right=bytes([66+i%26,0])
            elif i%8==5:left=bytes(rng.randrange(1,256) for _ in range(rng.randrange(0,20)))+b"\0";right=left
            elif i%8==6:left=bytes(rng.randrange(1,256) for _ in range(rng.randrange(0,20)))+b"\0";right=bytes(rng.randrange(1,256) for _ in range(rng.randrange(0,20)))+b"\0"
            else:left=b"\0";right=b"\0"
        if isinstance(left,bytes):
            left_addr,right_addr=STR_L,STR_R
            orig.cpu.mem_write(left_addr,left);cand.cpu.mem_write(left_addr,left)
            orig.cpu.mem_write(right_addr,right);cand.cpu.mem_write(right_addr,right)
        else:left_addr,right_addr=left,right
        for m in (orig,cand):
            m.cpu.mem_write(SLOT_L,left_addr.to_bytes(4,"big"));m.cpu.mem_write(SLOT_R,right_addr.to_bytes(4,"big"))
        result_o=orig.call(NAME,arg_l,arg_r);result_c=cand.call(NAME,arg_l,arg_r)
        if result_o!=result_c:raise AssertionError(f"case {i}: DOL={result_o}, candidate={result_c}")
        if orig.cpu.reg_read(UC_PPC_REG_1)!=STACK or cand.cpu.reg_read(UC_PPC_REG_1)!=STACK:raise AssertionError(f"case {i}: stack not restored")
        cases.append({"case":i,"result":result_o})
    report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},"elf_path":"build/research/func_800C9BD8_candidates.elf","elf_sha256":sha(elf),"source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol","research/func_800C9BD8_candidates.cpp","research/func_800C9BD8_candidate.ld","tools/verify_func_800C9BD8.py")},"dependencies":["strcmp at 0x80082A2C (verified separately)"],"scope":"256 DOL differential cases covering pointer identity, identical/different pointed-to strings, empty strings, and arbitrary nonzero byte strings; stack restoration checked."}
    REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8");print(json.dumps({"status":"passed","cases":len(cases),"function":NAME,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
