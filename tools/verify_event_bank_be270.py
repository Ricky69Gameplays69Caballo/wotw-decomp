"""Differentially verify the event-item reset and recursive initializer."""
import hashlib, json, random, struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME="func_800BE270"; START=0x800BE270; COUNT=0x80249F3C; EVENTS=0x80254B78; ITEMS=0x81500000; RESTORE=0x800BF4F8
SOURCE=ROOT/"research/event_bank_loader_candidates.cpp"; LINKER=ROOT/"research/event_bank_loader_candidates.ld"; REPORT=ROOT/"build/research/event-bank-be270-verification.json"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def be32(x): return struct.pack(">I",x&0xffffffff)
def setup(m, case):
    obj,mode,n,seed=case; c=m.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_MSR,0x2000); c.reg_write(UC_PPC_REG_13,0x802513A0)
    c.mem_write(COUNT,be32(n)); c.mem_write(EVENTS,bytes(0x400)); c.mem_write(ITEMS,bytes(0x1000))
    for i in range(n):
        event=0x81300000+i*0x40; item=ITEMS+i*0x100
        c.mem_write(EVENTS+i*4,be32(event)); c.mem_write(event+0x0c,be32(item))
    if obj not in (0,0xffffffff): c.mem_write(obj,bytes((seed*7+i*11)&255 for i in range(0x100))); c.mem_write(obj+0x74,be32(0xffffffff if seed&1 else 0x12345678))
    c.reg_write(UC_PPC_REG_3,obj); c.reg_write(UC_PPC_REG_4,mode)
def run(m, original, case):
    c=m.cpu; calls=[]
    def hook(uc,a,size,data):
        if a==RESTORE:
            calls.append((a,uc.reg_read(UC_PPC_REG_3))); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h=c.hook_add(UC_HOOK_CODE,hook); c.ctl_flush_tb(); c.emu_start(START if original else m.symbols[NAME],STOP,count=200000)
    if c.reg_read(UC_PPC_REG_PC)!=STOP: raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
    out=(tuple(calls),bytes(c.mem_read(EVENTS,0x400)),bytes(c.mem_read(ITEMS,0x1000)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_3))
    c.hook_del(h); return out
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/'baserom.dol'); zig,link=load_default_tools(); elf,commands=compile_cpp(zig,link,'event_bank_loader_candidates')
    old=PowerPCMachine(dol,{'original':(START,None)}); new=PowerPCMachine(dol,{NAME:(0,'gpr')},elf=elf)
    cases=[(0x81400000,0,0,1),(0,3,0,2),(0xffffffff,0,0,3),(0xffffffff,7,1,4),(0xffffffff,0x12345678,5,5),(0x81400000,0xabcdef01,0,7)]
    rng=random.Random(0xBE270)
    for i in range(40): cases.append((rng.choice((0,0xffffffff,0x81400000+i*0x100)),rng.getrandbits(32),rng.randrange(8),0xBE270+i))
    for case in cases:
        setup(old,case); setup(new,case); a=run(old,True,case); b=run(new,False,case)
        if a!=b: raise AssertionError({'case':case,'calls':(a[0],b[0]),'events_equal':a[1]==b[1],'items_equal':a[2]==b[2],'saved':a[3]==b[3],'stack':(a[4],b[4]),'return':(a[5],b[5])})
    report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:len(cases)},'per_function_addresses':{NAME:START},'scope':f'Compared the complete 160-byte reset helper in {len(cases)} pristine-DOL cases covering null, ordinary object, sentinel recursion with empty/populated registries, state gating, and varied modes. Compared restore-call trace, complete event list and item memory, saved registers, stack, and return state.','dependencies':['func_800BF4F8 intercepted identically'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},'compile_commands':commands}
    REPORT.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps({'status':'passed','cases':len(cases),'routine':NAME},indent=2))
if __name__=='__main__': main()
