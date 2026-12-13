"""Differentially verify per-channel event animation scaling."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_FPR1)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BEAA8";START=0x800BEAA8;RENDER=0x800C5590;OBJ=0x81350000
SOURCE=ROOT/"research/event_bank_animation_scale_candidates.cpp";LINKER=ROOT/"research/event_bank_animation_scale_candidates.ld";REPORT=ROOT/"build/research/event-bank-animation-scale-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bits(f):return struct.unpack('>I',struct.pack('>f',f))[0]
def setup(m,case):
    count,seed=case;c=m.cpu;r=random.Random(seed)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
    data=bytearray((seed*19+i*37)&255 for i in range(0x140));data[0x6c:0x70]=count.to_bytes(4,'big')
    for off in (0x7c,0x8c,0xd8):data[off:off+4]=struct.pack('>f',r.uniform(-4.0,4.0))
    for i in range(min(count,16)):
        data[0x2c+i*4:0x30+i*4]=(0x81360000+i*4).to_bytes(4,'big');data[0xdc+i*4:0xe0+i*4]=struct.pack('>f',r.uniform(-3.0,3.0))
    c.mem_write(OBJ,bytes(data));c.reg_write(UC_PPC_REG_3,OBJ)
def run(m,original):
    c=m.cpu;calls=[]
    def hook(uc,a,size,data):
        if a==RENDER:
            calls.append((uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_FPR1)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(START if original else m.symbols[NAME],STOP,count=50000)
    if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
    out=(tuple(calls),bytes(c.mem_read(OBJ,0x140)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_3))
    c.hook_del(h);return out
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'event_bank_animation_scale_candidates');old=PowerPCMachine(dol,{'original':(START,None)});new=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf)
    cases=[(0,0xBEAA8),(1,0xBEAA9),(3,0xBEAAA),(12,0xBEAAB),(16,0xBEAAC)]
    r=random.Random(0xBEAA8)
    for i in range(50):cases.append((r.randrange(17),0xBEAA8+i+1))
    for case in cases:
        setup(old,case);setup(new,case);a=run(old,True);b=run(new,False)
        if a!=b:raise AssertionError({'case':case,'calls_original':a[0],'calls_candidate':b[0],'memory_equal':a[1]==b[1],'saved':a[2]==b[2],'stack':(a[3],b[3]),'return':(a[4],b[4])})
    report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':f'Compared the 124-byte channel-scaling entrypoint in {len(cases)} cases with 0–16 channels and randomized finite single-precision factors. Renderer calls were intercepted identically; compared ordered channel/scale arguments, full object memory, saved registers, stack, and return state. The adjacent local entry at 0x800BEB24 remains a separate assembly fallback.','dependencies':['func_800C5590 intercepted identically'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},'compile_commands':commands}
    REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'routine':NAME},indent=2))
if __name__=='__main__':main()
