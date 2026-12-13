"""Compare the C5108 renderer-resource reclaim wrapper with the pristine DOL."""
import hashlib, json, random, struct
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3,
    UC_PPC_REG_13, UC_PPC_REG_14, UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_PC,
    UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR)

NAME, START = "func_800C5108", 0x800C5108
TABLE, RECORDS, RESOURCE = 0x8020921C, 0x80204E1C, 0x816C0000
E58, CF0, C6C = 0x800C4E58, 0x800C4CF0, 0x800C6C00
SOURCE, LINKER = ROOT / "research/func_800C5108_candidates.cpp", ROOT / "research/func_800C5108_candidates.ld"
REPORT = ROOT / "build/research/func-800C5108-verification.json"

def put(buf, off, value): buf[off:off+4] = struct.pack(">I", value & 0xffffffff)

def setup(m, seed, priority, status, live, handle, registry):
    c=m.cpu; r=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,r.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,struct.unpack(">Q",struct.pack(">d",i+.75))[0])
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,r.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,r.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,r.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    t=bytearray(r.randbytes(0x200)); put(t,0,RESOURCE); put(t,0x84,live); put(t,0x98,status); c.mem_write(TABLE,bytes(t))
    b=bytearray(r.randbytes(0x80)); put(b,0,handle); put(b,0x3c,priority); c.mem_write(RESOURCE,bytes(b))
    rec=bytearray(r.randbytes(64*0x98)); put(rec,handle*0x98,registry); c.mem_write(RECORDS,bytes(rec))

def run(m, entry):
    c=m.cpu; calls=[]
    def hook(uc, addr, size, data):
        if addr in (E58,CF0,C6C):
            calls.append((addr,uc.reg_read(UC_PPC_REG_3)))
            uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h=c.hook_add(UC_HOOK_CODE,hook); c.emu_start(entry,STOP,count=100000); c.hook_del(h)
    regs=(UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_13,*range(UC_PPC_REG_14,UC_PPC_REG_14+18))
    return (c.reg_read(UC_PPC_REG_3),calls,tuple(c.reg_read(x) for x in regs),
      tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),c.reg_read(UC_PPC_REG_LR),
      c.reg_read(UC_PPC_REG_CR)&0x00fff000,bytes(c.mem_read(TABLE,0x200)),
      bytes(c.mem_read(RECORDS,64*0x98)),bytes(c.mem_read(RESOURCE,0x80)))

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol")
    if dol.sha1!="a88f43e9a1ca1e2c09ad48f106d9341825ac54ab": raise ValueError("wrong DOL revision")
    zig,linker=load_default_tools(); elf,commands=compile_cpp(zig,linker,"func_800C5108_candidates")
    old=PowerPCMachine(dol,{NAME:(START,"gpr")}); new=PowerPCMachine(dol,{NAME:(START,"gpr")},elf=elf)
    cases=[]
    for p in (0,1,2,3,0x7fffffff,0x80000000,0xffffffff):
      for status in (0,1):
       for live in (0,0x816b1234): cases.append((p,status,live,7,11))
    for h in range(64): cases.append((2+h,0,0x816b0000+h*4,h,(63-h)))
    for i,(p,s,l,h,ri) in enumerate(cases):
      setup(old,0x51080000+i,p,s,l,h,ri); setup(new,0x51080000+i,p,s,l,h,ri)
      a=run(old,START); b=run(new,new.symbols[NAME])
      if a!=b: raise AssertionError({"case":i,"fixture":(p,s,l,h,ri),"calls":(a[1],b[1]),"return":(a[0],b[0]),"memory":(a[6:]==b[6:])})
    inputs=[Path(__file__),SOURCE,LINKER,elf,elf.with_suffix('.o'),ROOT/'baserom.dol']
    REPORT.write_text(json.dumps({"status":"passed","name":NAME,"address":START,"size":196,"dol_sha1":dol.sha1,"cases":len(cases),"calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"dependencies":["func_800C4E58 and func_800C4CF0 intercepted at call boundaries; func_800C6C00 executed from DOL"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest(),"source_sha256":{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs},"compile_commands":commands},indent=2)+'\n')
    print(f"PASS: {len(cases)} pristine-DOL differential cases")

if __name__=='__main__': main()
