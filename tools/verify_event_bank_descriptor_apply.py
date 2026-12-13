"""Differentially verify descriptor-driven event channel application."""
import hashlib,json,random,struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC,UC_PPC_REG_FPR1)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BEDA4";START=0x800BEDA4;SET=0x800C5634;SCALE=0x800C5590
OBJ=0x81350000;DESC=0x81370000;RENDER=0x81380000
SOURCE=ROOT/"research/event_bank_descriptor_apply_candidates.cpp";LINKER=ROOT/"research/event_bank_descriptor_apply_candidates.ld";REPORT=ROOT/"build/research/event-bank-descriptor-apply-verification.json"
EXTRA=(ROOT/"research/event_float_range_candidates.cpp",ROOT/"research/event_bank_animation_scale_candidates.cpp")
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def be32(x):return (x&0xffffffff).to_bytes(4,'big')
def f32(x):return struct.pack('>f',x)
def setup(m,case):
    count,descriptor_mode,render_count,seed=case;c=m.cpu;r=random.Random(seed)
    for i in range(32):c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
    obj=bytearray((seed*17+i*31)&255 for i in range(0x180));obj[0x18:0x1c]=be32(RENDER);obj[0x24:0x28]=be32(DESC);obj[0x6c:0x70]=be32(count)
    for off in (0x7c,0x8c,0xd8):obj[off:off+4]=f32(r.uniform(-3,3))
    for i in range(count):obj[0x2c+i*4:0x30+i*4]=be32(0x110+i);obj[0xdc+i*4:0xe0+i*4]=f32(r.uniform(-2,2));obj[0x120+i*4:0x124+i*4]=f32(r.uniform(-2,2))
    desc=bytearray(0x24)
    vals=[r.uniform(-2,2) for _ in range(4)]
    for off,val in zip((0x0c,0x10,0x1c,0x20),vals):desc[off:off+4]=f32(val)
    if descriptor_mode==1:
        for off in (0x0c,0x10,0x1c,0x20):desc[off:off+4]=f32(1.0)
    elif descriptor_mode==2:
        for off in (0x1c,0x20):desc[off:off+4]=f32(1.0)
    elif descriptor_mode==3:
        for off in (0x0c,0x10):desc[off:off+4]=f32(1.0)
    render=bytearray((seed*7+i*13)&255 for i in range(0x180));render[0x6c:0x70]=be32(render_count)
    for off in (0x7c,0x8c,0xd8):render[off:off+4]=f32(r.uniform(-2,2))
    for i in range(render_count):render[0x2c+i*4:0x30+i*4]=be32(0x210+i);render[0xdc+i*4:0xe0+i*4]=f32(r.uniform(-2,2));render[0x120+i*4:0x124+i*4]=f32(r.uniform(-2,2))
    c.mem_write(OBJ,bytes(obj));c.mem_write(DESC,bytes(desc));c.mem_write(RENDER,bytes(render));c.reg_write(UC_PPC_REG_3,OBJ)
def run(m,original):
    c=m.cpu;calls=[]
    def hook(uc,a,size,data):
        if a in (SET,SCALE):
            calls.append((a,uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_FPR1)));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h=c.hook_add(UC_HOOK_CODE,hook);c.ctl_flush_tb();c.emu_start(START if original else m.symbols[NAME],STOP,count=100000)
    if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
    out=(tuple(calls),bytes(c.mem_read(OBJ,0x180)),bytes(c.mem_read(DESC,0x24)),bytes(c.mem_read(RENDER,0x180)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_3))
    c.hook_del(h);return out
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n');dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'event_bank_descriptor_apply_candidates',EXTRA);old=PowerPCMachine(dol,{'original':(START,None)});new=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf)
    cases=[(0,0,0,1),(1,1,1,2),(3,0,2,3),(8,2,4,4),(4,3,0,5),(16,0,16,6)]
    r=random.Random(0xBEDA4)
    for i in range(56):cases.append((r.randrange(17),r.randrange(4),r.randrange(17),0xBEDA4+i))
    for case in cases:
        setup(old,case);setup(new,case);a=run(old,True);b=run(new,False)
        if a!=b:raise AssertionError({'case':case,'calls_original':a[0],'calls_candidate':b[0],'object_equal':a[1]==b[1],'descriptor_equal':a[2]==b[2],'renderer_equal':a[3]==b[3],'saved':a[4]==b[4],'stack':(a[5],b[5]),'return':(a[6],b[6])})
    report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':f'Compared the 224-byte descriptor application helper in {len(cases)} cases with variable object/renderer channel counts and sentinel/ranged descriptors. Float conversion and scale application ran as candidate code on the candidate side and DOL code on the original side; renderer setter calls were intercepted identically. Compared call traces, full object/descriptor/renderer memory, saved registers, stack, and return.','dependencies':['func_800BEC64 and func_800BEAA8 ran as candidate/DOL respectively; func_800C5634 and func_800C5590 intercepted identically'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__)),'research/event_float_range_candidates.cpp':sha(EXTRA[0]),'research/event_bank_animation_scale_candidates.cpp':sha(EXTRA[1])},'compile_commands':commands}
    REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(cases),'routine':NAME},indent=2))
if __name__=='__main__':main()
