"""Differentially verify the event resource-availability predicate."""
import hashlib,json,random
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800C4220";START=0x800C4220;QUERY=0x800C4C84;FLAG=0x80249730;RECORDS=0x8020741C;AVAIL=0x80208D1C
SOURCE=ROOT/"research/event_bank_resource_predicate_candidates.cpp";LINKER=ROOT/"research/event_bank_resource_predicate_candidates.ld";REPORT=ROOT/"build/research/event-bank-resource-predicate-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def be32(x):return (x&0xffffffff).to_bytes(4,'big')
def setup(m,case):
    flag,res,index,status,typ,enabled,seed=case;c=m.cpu;r=random.Random(seed)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0);c.reg_write(UC_PPC_REG_3,res)
    c.mem_write(FLAG,be32(flag));c.mem_write(RECORDS,bytes(0x400));c.mem_write(AVAIL,bytes(0x400))
    if index>=0:
        c.mem_write(RECORDS+index*0x64,be32(typ));c.mem_write(RECORDS+index*0x64+0x5c,be32(status));c.mem_write(AVAIL+typ*4,be32(enabled))
def run(m,original,case):
    c=m.cpu;trace=[];idx=case[2]
    def hook(uc,a,size,data):
        if a==QUERY:
            trace.append(uc.reg_read(UC_PPC_REG_3));uc.reg_write(UC_PPC_REG_3,idx);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(START if original else m.symbols[NAME],STOP,count=10000)
    if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
    out=(tuple(trace),c.reg_read(UC_PPC_REG_3),bytes(c.mem_read(FLAG,4)),bytes(c.mem_read(RECORDS,0x400)),bytes(c.mem_read(AVAIL,0x400)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1))
    c.hook_del(h);return out
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'event_bank_resource_predicate_candidates');old=PowerPCMachine(dol,{'original':(START,None)});new=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf)
    cases=[(0,77,2,1,3,1,1),(1,12,-1,1,3,1,2),(1,13,2,0,3,1,3),(1,14,2,1,3,0,4),(1,15,2,1,3,1,5)]
    r=random.Random(0xC4220)
    for i in range(72):cases.append((r.randrange(2),r.getrandbits(32),r.choice((-1,0,1,2,3)),r.randrange(2),r.randrange(16),r.randrange(2),0xC4220+i))
    for case in cases:
        setup(old,case);setup(new,case);a=run(old,True,case);b=run(new,False,case)
        if a!=b:raise AssertionError({'case':case,'trace':(a[0],b[0]),'return':(a[1],b[1]),'flag':a[2]==b[2],'records':a[3]==b[3],'availability':a[4]==b[4],'saved':a[5]==b[5],'stack':(a[6],b[6])})
    report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':f'Compared the full 128-byte resource predicate in {len(cases)} cases covering the global enable gate, negative/mapped indices, empty/present records, and enabled/disabled resource types. The lookup boundary was intercepted identically; compared call trace, result, complete table bytes, saved registers, and stack.','dependencies':['func_800C4C84 intercepted identically'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},'compile_commands':commands}
    REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'routine':NAME},indent=2))
if __name__=='__main__':main()
