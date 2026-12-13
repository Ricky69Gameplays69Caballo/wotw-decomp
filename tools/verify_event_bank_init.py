"""Differentially verify event-system zero/state initialization."""
import hashlib,json,random
from pathlib import Path
from unicorn.ppc_const import (UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_13,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME="func_800BD464";START=0x800BD464;REGION=0x801FC000;SIZE=0x8400
SOURCE=ROOT/"research/event_bank_loader_candidates.cpp";LINKER=ROOT/"research/event_bank_loader_candidates.ld";REPORT=ROOT/"build/research/event-bank-init-verification.json"
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(m,seed):
 c=m.cpu;rng=random.Random(seed)
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000);c.reg_write(UC_PPC_REG_13,0x802513A0)
 c.mem_write(REGION,bytes(rng.randrange(256) for _ in range(SIZE)))
 for a in (0x80249F3C,0x80249D6C,0x80249D68):c.mem_write(a,rng.getrandbits(32).to_bytes(4,'big'))
def run(m,original):
 c=m.cpu;c.emu_start(START if original else m.symbols[NAME],STOP,count=100000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError(hex(c.reg_read(UC_PPC_REG_PC)))
 return (bytes(c.mem_read(REGION,SIZE)),bytes(c.mem_read(0x80249D68,0x1d8)),tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(19,32)),c.reg_read(UC_PPC_REG_1))
def main():
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/"baserom.dol");zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,"event_bank_loader_candidates")
 old=PowerPCMachine(dol,{"original":(START,None)});new=PowerPCMachine(dol,{NAME:(0,"gpr")},elf=elf)
 for i in range(32):
  setup(old,0xBD464+i);setup(new,0xBD464+i);a=run(old,True);b=run(new,False)
  if a!=b:raise AssertionError({"case":i,"diffs":[(j,a[0][j],b[0][j]) for j in range(SIZE) if a[0][j]!=b[0][j]][:24],"globals_equal":a[1]==b[1],"saved":a[2]==b[2],"stack":(a[3],b[3])})
 report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:32},"per_function_addresses":{NAME:START},"scope":"Complete 140-byte initializer compared in 32 pristine-DOL runs from distinct randomized memory states. Compared the full 0x8400-byte affected region, relevant globals, callee-saved registers and stack. The DOL memset routine executed in both runs.","dependencies":["memset executed from the pristine DOL in both runs"],"elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
 REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":32,"routine":NAME},indent=2))
if __name__=="__main__":main()
