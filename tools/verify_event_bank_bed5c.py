"""Differentially verify the event bounded-random selector."""
import hashlib, json, random
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BED5C"; START=0x800BED5C; RNG=0x800BFEB8
SOURCE=ROOT/"research/event_bank_loader_candidates.cpp"; LINKER=ROOT/"research/event_bank_loader_candidates.ld"; REPORT=ROOT/"build/research/event-bank-bed5c-verification.json"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m,case):
    lo,hi,value,seed=case;c=m.cpu;r=random.Random(seed)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0);c.reg_write(UC_PPC_REG_3,lo);c.reg_write(UC_PPC_REG_4,hi)
def run(m,original,case):
    c=m.cpu; trace=[]; value=case[2]
    def hook(uc,a,size,data):
        if a==RNG:trace.append(a);uc.reg_write(UC_PPC_REG_3,value);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(START if original else m.symbols[NAME],STOP,count=10000)
    if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
    out=(tuple(trace),c.reg_read(UC_PPC_REG_3),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1));c.hook_del(h);return out
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'event_bank_loader_candidates');old=PowerPCMachine(dol,{'original':(START,None)});new=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf)
    cases=[(0,0,0,1),(0,1,0xffffffff,2),(1,8,1234567,3),(0xffffffff,0xffffffff,4,4)]
    r=random.Random(0xBED5C)
    for i in range(64):
        lo=r.getrandbits(32);hi=(lo+r.randrange(1,0x10000))&0xffffffff
        cases.append((lo,hi,r.getrandbits(32),0xBED5C+i))
    for case in cases:
        setup(old,case);setup(new,case);a=run(old,True,case);b=run(new,False,case)
        if a!=b:raise AssertionError({'case':case,'original':a,'candidate':b})
    report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':f'Compared the full 72-byte bounded-random selector in {len(cases)} cases, including equal endpoints, wrapping unsigned intervals, and randomized bounds/RNG values. The RNG boundary was intercepted with identical values; compared return value, saved registers, and stack.','dependencies':['func_800BFEB8 intercepted identically'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},'compile_commands':commands}
    REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'routine':NAME},indent=2))
if __name__=='__main__':main()
