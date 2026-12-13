"""Differentially verify the event channel descriptor update entry."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_FPR1,UC_PPC_REG_FPR2)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BEB24";START=0x800BEB24;CONVERT=0x800BEC64;RENDER_SET=0x800C5634;RENDER_SCALE=0x800C5590
OBJ=0x81350000;MANAGER=0x81370000;DESCRIPTORS=0x81380000;RENDER_DATA=0x81390000
SOURCE=ROOT/"research/event_bank_channel_update_candidates.cpp";LINKER=ROOT/"research/event_bank_channel_update_candidates.ld";REPORT=ROOT/"build/research/event-bank-channel-update-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def be32(x):return (x&0xffffffff).to_bytes(4,'big')
def f32(x):return struct.pack('>f',x)
def dbits(x):return struct.unpack('>Q',struct.pack('>d',x))[0]
def setup(m,case):
    count,index,selected,channels,descriptor_mode,seed=case;c=m.cpu;r=random.Random(seed)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
    obj=bytearray((seed*13+i*29)&255 for i in range(0x180));obj[0x6c:0x70]=be32(count)
    for off in (0x7c,0x8c,0xd8,0x11c):obj[off:off+4]=f32(r.uniform(-3,3))
    for i in range(count):obj[0x2c+i*4:0x30+i*4]=be32(channels[i])
    manager=bytearray(0x100);manager[0x7c:0x80]=be32(DESCRIPTORS)
    desc=bytearray(0x24*(index+1))
    vals=[r.uniform(-2,2) for _ in range(8)]
    for off,val in zip((0x0c,0x10,0x1c,0x20),vals):desc[index*0x24+off:index*0x24+off+4]=f32(val)
    if descriptor_mode==1:
        for off in (0x0c,0x10,0x1c,0x20):desc[index*0x24+off:index*0x24+off+4]=f32(1.0)
    elif descriptor_mode==2:
        for off in (0x1c,0x20):desc[index*0x24+off:index*0x24+off+4]=f32(1.0)
    obj[8:12]=be32(MANAGER);obj[0x18:0x1c]=be32(RENDER_DATA)
    c.mem_write(OBJ,bytes(obj));c.mem_write(MANAGER,bytes(manager));c.mem_write(DESCRIPTORS,bytes(desc));c.mem_write(RENDER_DATA,bytes(0x140));c.mem_write(RENDER_DATA+0x11c,f32(r.uniform(-2,2)))
    c.reg_write(UC_PPC_REG_3,OBJ);c.reg_write(UC_PPC_REG_4,index);c.reg_write(UC_PPC_REG_5,selected)
def run(m,original):
    c=m.cpu;calls=[]
    def hook(uc,a,size,data):
        if a in (RENDER_SET,RENDER_SCALE):
            calls.append((a,uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_FPR1)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(START if original else m.symbols[NAME],STOP,count=50000)
    if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
    out=(tuple(calls),bytes(c.mem_read(OBJ,0x180)),bytes(c.mem_read(MANAGER,0x100)),bytes(c.mem_read(DESCRIPTORS,0x100)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_3))
    c.hook_del(h);return out
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'event_bank_channel_update_candidates',(ROOT/'research/event_float_range_candidates.cpp',));old=PowerPCMachine(dol,{'original':(START,None)});new=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf)
    cases=[(0,0,1,(1,),0,1),(1,0,1,(1,),0,2),(3,1,7,(2,7,9),0,3),(4,2,10,(2,7,9,10),1,4),(3,0,8,(8,9,10),2,5),(2,0,0,(0,1),0,6),(4,3,99,(2,7,9,10),0,7)]
    r=random.Random(0xBEB24)
    for i in range(58):
        count=r.randrange(0,9);chs=tuple(r.randrange(-4,12) for _ in range(count));sel=r.choice(chs) if chs and i%3 else r.randrange(-5,15)
        cases.append((count,r.randrange(5),sel,chs,r.randrange(3),0xBEB24+i))
    for case in cases:
        setup(old,case);setup(new,case);a=run(old,True);b=run(new,False)
        if a!=b:raise AssertionError({'case':case,'calls_original':a[0],'calls_candidate':b[0],'object_equal':a[1]==b[1],'manager_equal':a[2]==b[2],'descriptors_equal':a[3]==b[3],'saved':a[4]==b[4],'stack':(a[5],b[5]),'return':(a[6],b[6])})
    report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':f'Compared the 320-byte local event channel-update entry in {len(cases)} cases across missing/present channels, first/middle/last matches, sentinel/default descriptors, and varied ranges. Renderer boundaries were intercepted identically; float-range selection ran as candidate code on the candidate side and DOL code on the original side. Compared ordered calls, complete object/descriptor state, ABI registers, stack, and return.','dependencies':['func_800BEC64 ran as candidate/DOL respectively; func_800C5634 and func_800C5590 intercepted identically'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__)),'research/event_float_range_candidates.cpp':sha(ROOT/'research/event_float_range_candidates.cpp')},'compile_commands':commands}
    REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'routine':NAME},indent=2))
if __name__=='__main__':main()
