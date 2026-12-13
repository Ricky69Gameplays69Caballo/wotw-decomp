"""Differentially verify renderer color-channel setting for event state."""
import hashlib,json,random
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_FPR1)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800C5634";START=0x800C5634;LOG=0x800C03A8;QUERY=0x800C4C84;FLAG=0x80249730;STATE=0x8020741C;COLORS=0x80204E1C
SOURCE=ROOT/"research/event_renderer_channel_candidates.cpp";LINKER=ROOT/"research/event_renderer_channel_candidates.ld";REPORT=ROOT/"build/research/event-renderer-channel-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dbits(x):return __import__('struct').unpack('>Q',__import__('struct').pack('>d',float(x)))[0]
def setup(m,case):
    enabled,channel,index,active,primary,secondary,value,seed=case;c=m.cpu;r=random.Random(seed)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0);c.reg_write(UC_PPC_REG_3,channel);c.reg_write(UC_PPC_REG_FPR1,dbits(value))
    c.mem_write(FLAG,(enabled&0xffffffff).to_bytes(4,'big'));c.mem_write(STATE,bytes((seed*7+i*19)&255 for i in range(0x400)))
    c.mem_write(COLORS,bytes((seed*5+i*23)&255 for i in range(8*0x98+0x60)))
    if index>=0:
        rec=STATE+index*0x64;c.mem_write(rec,primary.to_bytes(4,'big'));c.mem_write(rec+4,(secondary&0xffffffff).to_bytes(4,'big'));c.mem_write(rec+0x5c,(active&0xffffffff).to_bytes(4,'big'))
def run(m,original,case):
    c=m.cpu;trace=[];index=case[2]
    def hook(uc,a,size,data):
        if a==LOG:
            trace.append(('log',uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR));return
        if a==QUERY:
            trace.append(('query',uc.reg_read(UC_PPC_REG_3)));uc.reg_write(UC_PPC_REG_3,index);uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(START if original else m.symbols[NAME],STOP,count=30000)
    if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
    out=(tuple(trace),bytes(c.mem_read(STATE,0x400)),bytes(c.mem_read(COLORS,8*0x98+0x60)),bytes(c.mem_read(FLAG,4)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1))
    c.hook_del(h);return out
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'event_renderer_channel_candidates');old=PowerPCMachine(dol,{'original':(START,None)});new=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf)
    cases=[(0,17,1,1,2,3,0.5,1),(1,17,-1,1,2,3,0.5,2),(1,17,2,0,2,3,0.5,3),(1,17,2,1,2,-1,0.0,4),(1,17,2,1,1,3,0.5,5),(1,17,2,1,7,0,2.0,6)]
    r=random.Random(0xC5634)
    for i in range(72):cases.append((r.randrange(2),r.getrandbits(32),r.choice((-1,0,1,2,3,4,5)),r.randrange(2),r.randrange(8),r.choice((-1,0,1,2,3,4,5,6,7)),r.uniform(-1,2),0xC5634+i))
    for case in cases:
        setup(old,case);setup(new,case);a=run(old,True,case);b=run(new,False,case)
        if a!=b:raise AssertionError({'case':case,'trace':(a[0],b[0]),'state_equal':a[1]==b[1],'colors_equal':a[2]==b[2],'flag_equal':a[3]==b[3],'saved':a[4]==b[4],'stack':(a[5],b[5])})
    report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':f'Compared the full 220-byte renderer color-channel setter in {len(cases)} cases covering global enable, channel lookup misses, inactive/active records, primary/secondary color slots, negative secondary sentinel, and value clamping/conversion. Logger and lookup boundaries were intercepted identically; func_800C5A78 ran directly from DOL on both sides. Compared call trace, full event/color tables, saved registers, and stack.','dependencies':['func_800C03A8 and func_800C4C84 intercepted identically; func_800C5A78 executed from DOL'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},'compile_commands':commands}
    REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'routine':NAME},indent=2))
if __name__=='__main__':main()
