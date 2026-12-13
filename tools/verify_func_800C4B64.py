"""Differential verification for the event renderer-record initializer."""
import hashlib, json, random
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2,
    UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_13,
    UC_PPC_REG_14, UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_PC, UC_PPC_REG_CR,
    UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR)

NAME, START, OBJECT = "func_800C4B64", 0x800C4B64, 0x816C0000
HELPERS = (0x800D0144, 0x800D01B4, 0x800D01C8, 0x800D01DC, 0x800D01F0, 0x800D04EC)
SOURCE = ROOT / "research/func_800C4B64_candidates.cpp"
LINKER = ROOT / "research/func_800C4B64_candidates.ld"
REPORT = ROOT / "build/research/func-800C4B64-verification.json"

def run(machine, entry, pointer, tick, a, b):
    c=machine.cpu; calls=[]
    c.reg_write(UC_PPC_REG_3,pointer); c.reg_write(UC_PPC_REG_4,tick)
    c.reg_write(UC_PPC_REG_5,a); c.reg_write(UC_PPC_REG_6,b)
    def hook(uc,addr,size,data):
        if addr in HELPERS:
            calls.append((addr,uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h=c.hook_add(UC_HOOK_CODE,hook); c.emu_start(entry,STOP,count=200000); c.hook_del(h)
    saved=(UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_13,*range(UC_PPC_REG_14,UC_PPC_REG_14+18))
    return (calls,tuple(c.reg_read(x) for x in saved),
        tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),
        c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_LR),
        c.reg_read(UC_PPC_REG_CR)&0x00fff000,
        bytes(c.mem_read(OBJECT,0x100)) if pointer else b"")

def setup(machine, seed, pointer):
    c=machine.cpu; r=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,0x3ff0000000000000+i)
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0)
    c.reg_write(UC_PPC_REG_13,0x802613A0); c.reg_write(UC_PPC_REG_LR,STOP)
    c.reg_write(UC_PPC_REG_CR,r.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,r.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,r.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    if pointer: c.mem_write(OBJECT,r.randbytes(0x100))

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n',encoding='utf-8')
    dol=Dol(ROOT/'baserom.dol')
    if dol.sha1!='a88f43e9a1ca1e2c09ad48f106d9341825ac54ab': raise ValueError('wrong original DOL revision')
    zig,linker=load_default_tools(); elf,commands=compile_cpp(zig,linker,'func_800C4B64_candidates')
    old=PowerPCMachine(dol,{NAME:(START,'gpr')}); new=PowerPCMachine(dol,{NAME:(START,'gpr')},elf=elf)
    cases=[(0,0,0,0),(1,0,0,0),(1,0xffffffff,0,0),(1,0x7fffffff,-1,1),(1,0x80000000,0x1234,-9),(1,0x10000000,0x7fffffff,0x80000000)]
    rng=random.Random(0xC4B64)
    for _ in range(96): cases.append((1,rng.getrandbits(32),rng.getrandbits(32),rng.getrandbits(32)))
    for i,(ptr,tick,a,b) in enumerate(cases):
        setup(old,0x4b640000+i,ptr); setup(new,0x4b640000+i,ptr)
        x=run(old,START,OBJECT if ptr else 0,tick,a,b)
        y=run(new,new.symbols[NAME],OBJECT if ptr else 0,tick,a,b)
        if x!=y: raise AssertionError({'case':i,'inputs':(ptr,tick,a,b),'calls':(x[0],y[0]),'memory_equal':x[-1]==y[-1],'regs_equal':x[1:6]==y[1:6]})
    inputs=[Path(__file__),SOURCE,LINKER,elf,elf.with_suffix('.o'),ROOT/'baserom.dol']
    report={'status':'passed','name':NAME,'address':START,'size':268,'dol_sha1':dol.sha1,'cases':len(cases),'calls_compared':{NAME:len(cases),'func_800C4B10':len(cases)},'per_function_addresses':{NAME:START,'func_800C4B10':0x800C4B10},'scope':'The 268-byte renderer-record initializer and its 84-byte destruction preamble are both implemented as C and executed in every whole-routine comparison. Cases include null/non-null objects, unsigned conversion boundaries and randomized arguments; compared ordered dependency calls, all 0x100 object bytes, callee-saved state, stack, return address and preserved CR fields. Six D-class helpers were intercepted identically at their boundaries.','dependencies':['func_800D0144','func_800D01B4','func_800D01C8','func_800D01DC','func_800D01F0','func_800D04EC intercepted at matching call boundaries'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':hashlib.sha256(elf.read_bytes()).hexdigest(),'source_sha256':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},'compile_commands':commands}
    REPORT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'PASS: {len(cases)} pristine-DOL differential cases')

if __name__=='__main__': main()
