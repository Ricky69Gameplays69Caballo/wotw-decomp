"""Differentially verify the complete renderer resource record initializer."""
import hashlib, json, random
from pathlib import Path
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_13, UC_PPC_REG_14
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME="func_800C5480"; START=0x800C5480; BASE=0x816A0000
SOURCE=ROOT/"research/func_800C5480_candidates.cpp"; LINKER=ROOT/"research/func_800C5480_candidates.ld"
REPORT=ROOT/"build/research/func-800C5480-verification.json"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m,seed):
    c=m.cpu; r=random.Random(seed)
    c.mem_write(BASE,bytes(r.getrandbits(8) for _ in range(0x80)))
    for i in range(32): c.reg_write(UC_PPC_REG_14+i, r.getrandbits(32))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_MSR,0x2000); c.reg_write(UC_PPC_REG_13,0x802513A0)
    c.reg_write(UC_PPC_REG_3,BASE)
def run(m,entry):
    c=m.cpu; c.ctl_flush_tb(); c.emu_start(entry,STOP,count=1000)
    if c.reg_read(UC_PPC_REG_PC)!=STOP: raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
    return bytes(c.mem_read(BASE,0x80)), tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)), c.reg_read(UC_PPC_REG_1), c.reg_read(UC_PPC_REG_LR)
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol"); zig,link=load_default_tools(); elf,commands=compile_cpp(zig,link,"func_800C5480_candidates")
    old=PowerPCMachine(dol,{NAME:(START,None)}); new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
    for seed in range(96):
        setup(old,seed); setup(new,seed); a=run(old,START); b=run(new,new.symbols[NAME])
        if a!=b: raise AssertionError({"seed":seed,"memory_equal":a[0]==b[0],"saved_equal":a[1]==b[1],"stack":(a[2],b[2])})
    report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:96},"per_function_addresses":{NAME:START},"scope":"Complete 132-byte leaf initializer compared in 96 pristine-DOL runs with randomized surrounding record and ABI state. Compared all 0x80 record bytes (including preserved opaque word +0x10 and guard bytes), callee-saved registers, stack, and return address. No dependencies intercepted.","dependencies":[],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(json.dumps({"status":"passed","cases":96,"routine":NAME},indent=2))
if __name__=="__main__": main()
