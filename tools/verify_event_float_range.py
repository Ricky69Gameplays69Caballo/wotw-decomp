"""Differentially verify conversion and selection for event float ranges."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_FPR1,UC_PPC_REG_FPR2)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BEC64";START=0x800BEC64;RNG=0x800BFEB8
SOURCE=ROOT/"research/event_float_range_candidates.cpp";LINKER=ROOT/"research/event_float_range_candidates.ld";REPORT=ROOT/"build/research/event-float-range-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dbits(x):return struct.unpack('>Q',struct.pack('>d',float(x)))[0]
def setup(m,case):
    low,high,value,seed=case;c=m.cpu;r=random.Random(seed)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
    c.reg_write(UC_PPC_REG_FPR1,dbits(low));c.reg_write(UC_PPC_REG_FPR2,dbits(high))
def run(m,original,case):
    c=m.cpu;calls=[];value=case[2]
    def hook(uc,a,size,data):
        if a==RNG:
            calls.append(a);uc.reg_write(UC_PPC_REG_3,value);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(START if original else m.symbols[NAME],STOP,count=20000)
    if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError({'pc':hex(c.reg_read(UC_PPC_REG_PC)),'case':case})
    out=(tuple(calls),c.reg_read(UC_PPC_REG_FPR1),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1))
    c.hook_del(h);return out
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'event_float_range_candidates');old=PowerPCMachine(dol,{'original':(START,None)});new=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf)
    cases=[(0.0,0.0,0,1),(-1.0,1.0,0xffffffff,2),(0.125,0.875,123456789,3),(2.0,2.0,999,4),(-1000.0,-999.0,0x80000000,5),(10.0,-10.0,0x7fffffff,6),(-2147483.0,2147483.0,0x12345678,7),(2200000.0,2200003.0,0x87654321,8),(2147484.0,2147485.0,0xFFFFFFFE,9)]
    r=random.Random(0xBEC64)
    for i in range(72):
        lo=r.uniform(-500000.0,500000.0);hi=lo+r.uniform(-2000.0,2000.0)
        cases.append((lo,hi,r.getrandbits(32),0xBEC64+i))
    for case in cases:
        setup(old,case);setup(new,case);a=run(old,True,case);b=run(new,False,case)
        if a!=b:raise AssertionError({'case':case,'original':a,'candidate':b})
    report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':f'Compared the complete 248-byte float-range selector in {len(cases)} cases across equal/reversed bounds, negative and positive values, signed-conversion boundary values, and randomized bounds/RNG values. The random source was intercepted identically; compared return float bits, RNG trace, saved registers, stack, and return state.','dependencies':['func_800BFEB8 intercepted identically'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},'compile_commands':commands}
    REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'routine':NAME},indent=2))
if __name__=='__main__':main()
