"""Verify reverse marker scanning over the stream ring buffers."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,STACK,STOP,load_default_tools
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR
NAME,ADDRESS="func_800C6E38",0x800C6E38
STREAM,BUF0,BUF1=0x816A0000,0x81700000,0x81800000
CASES=[(0,[]),(1,[]),(0,[(0x7FF8,0x01,0x02)]),(0,[(0,0xAA,0xBB)]),
       (1,[(0x1230,0x09,0x08)]),(1,[(0x10,0x01,0),(0x100,0,0x01),(0x7000,0x03,0x04)]),
       (0,[(0x100,0x05,0x06),(0x7FF0,0x07,0x08)])]
def build():
 zig,ld=load_default_tools();env=os.environ.copy()
 for key,n in (("ZIG_GLOBAL_CACHE_DIR","c6e38-global"),("ZIG_LOCAL_CACHE_DIR","c6e38-local")):
  p=ROOT/"build"/n;p.mkdir(parents=True,exist_ok=True);env[key]=str(p)
 src=ROOT/"research/func_800C6E38_candidates.cpp";obj=ROOT/"build/research/func_800C6E38.o";elf=ROOT/"build/research/func_800C6E38.elf"
 subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(src),"-o",str(obj)],cwd=ROOT,env=env,check=True)
 subprocess.run([str(ld),"-m","elf32ppc","-T",str(ROOT/"research/func_800C6E38.ld"),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True);return elf
def run(dol,elf,candidate,raw_flag,markers):
 m=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None,use_original_symbols=candidate);c=m.cpu
 d=bytearray(0xF0);d[0x64:0x68]=(raw_flag&0xffffffff).to_bytes(4,"big");d[0x54:0x58]=BUF0.to_bytes(4,"big");d[0x58:0x5C]=BUF1.to_bytes(4,"big");c.mem_write(STREAM,bytes(d))
 c.mem_write(BUF0,bytes(0x8000));c.mem_write(BUF1,bytes(0x8000))
 selected=BUF1 if raw_flag==0 else BUF0
 for off,a,b in markers:c.mem_write(selected+off,bytes((a,b)))
 initial_desc=bytes(c.mem_read(STREAM,0xF0));initial0=bytes(c.mem_read(BUF0,0x8000));initial1=bytes(c.mem_read(BUF1,0x8000))
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,0)
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802613A0)
 result=m.call(NAME,STREAM)
 return result,bytes(c.mem_read(STREAM,0xF0))==initial_desc,bytes(c.mem_read(BUF0,0x8000))==initial0,bytes(c.mem_read(BUF1,0x8000))==initial1,c.reg_read(UC_PPC_REG_1)
def main():
 elf,dol=build(),Dol(ROOT/"baserom.dol")
 for raw,markers in CASES:
  o=run(dol,elf,False,raw,markers);c=run(dol,elf,True,raw,markers)
  if o!=c:raise SystemExit(f"flag={raw:#x} markers={markers}: DOL={o}, C={c}")
 tracked=["research/func_800C6E38_candidates.cpp","research/func_800C6E38.ld","tools/verify_func_800C6E38.py","tools/ppc_harness.py","tools/dol.py"]
 report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},"comparison":"latest two-byte nonzero marker position and untouched stream/buffer memory matched across empty, partial, boundary and multiple-marker fixtures","source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_800C6E38.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_800C6E38.elf").read_bytes()).hexdigest()}
 (ROOT/"build/research/func-800C6E38-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")
if __name__=="__main__":main()
