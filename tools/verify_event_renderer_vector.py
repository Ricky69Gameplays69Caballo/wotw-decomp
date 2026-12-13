"""Differentially verify the normalized renderer vector setter."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_FPR1,UC_PPC_REG_FPR2)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800C5710";START=0x800C5710;LOG=0x800C03A8;QUERY=0x800C4C84;FLAG=0x80249730;DIVISOR=0x8024971C;TABLE=0x8020741C
SOURCE=ROOT/"research/event_renderer_vector_candidates.cpp";LINKER=ROOT/"research/event_renderer_vector_candidates.ld";REPORT=ROOT/"build/research/event-renderer-vector-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dbits(x):return struct.unpack('>Q',struct.pack('>d',float(x)))[0]
def f32(x):return struct.pack('>f',x)
def setup(m,case):
    enabled,resource,index,active,x,y,divisor,seed=case;c=m.cpu;r=random.Random(seed)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0);c.reg_write(UC_PPC_REG_3,resource);c.reg_write(UC_PPC_REG_FPR1,dbits(x));c.reg_write(UC_PPC_REG_FPR2,dbits(y))
    c.mem_write(FLAG,(enabled&0xffffffff).to_bytes(4,'big'));c.mem_write(DIVISOR,f32(divisor));c.mem_write(TABLE,bytes((seed*11+i*19)&255 for i in range(0x400)))
    if index>=0:c.mem_write(TABLE+index*0x64+0x5c,(active&0xffffffff).to_bytes(4,'big'))
def run(m,original,case):
    c=m.cpu;trace=[];index=case[2]
    def hook(uc,a,size,data):
        if a==LOG:
            trace.append(('log',uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
        if a==QUERY:
            trace.append(('query',uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_3,index);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(START if original else m.symbols[NAME],STOP,count=20000)
    if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
    out=(tuple(trace),bytes(c.mem_read(TABLE,0x400)),bytes(c.mem_read(FLAG,4)),bytes(c.mem_read(DIVISOR,4)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1))
    c.hook_del(h);return out
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'event_renderer_vector_candidates');old=PowerPCMachine(dol,{'original':(START,None)});new=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf)
    cases=[(0,7,1,1,1.0,2.0,1.0,1),(1,7,-1,1,1.0,2.0,1.0,2),(1,7,2,0,1.0,2.0,1.0,3),(1,7,2,1,128.0,-64.0,256.0,4),(1,7,2,1,-20.0,40.0,10.0,5)]
    r=random.Random(0xC5710)
    for i in range(72):cases.append((r.randrange(2),r.getrandbits(32),r.choice((-1,0,1,2,3,4,5)),r.randrange(2),r.uniform(-500,500),r.uniform(-500,500),r.uniform(0.05,100),0xC5710+i))
    for case in cases:
        setup(old,case);setup(new,case);a=run(old,True,case);b=run(new,False,case)
        if a!=b:raise AssertionError({'case':case,'trace':(a[0],b[0]),'table_equal':a[1]==b[1],'flag':a[2]==b[2],'divisor':a[3]==b[3],'saved':a[4]==b[4],'stack':(a[5],b[5])})
    report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':f'Compared the complete 172-byte two-axis renderer setter in {len(cases)} cases covering the global enable gate, lookup miss, inactive/active records, signed axes, and varied divisors. Logger and lookup boundaries were intercepted identically; compared trace, full event table, globals, saved registers, and stack.','dependencies':['func_800C03A8 and func_800C4C84 intercepted identically'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},'compile_commands':commands}
    REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'routine':NAME},indent=2))
if __name__=='__main__':main()
