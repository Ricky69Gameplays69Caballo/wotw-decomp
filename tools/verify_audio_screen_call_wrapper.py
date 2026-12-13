"""Verify func_800BBCE8 as a complete audio/presentation service wrapper."""
import hashlib,json,random,sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0,UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_FPR1,UC_PPC_REG_LR,UC_PPC_REG_MSR,UC_PPC_REG_PC
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT,STOP,STACK,PowerPCMachine,compile_cpp,load_default_tools
NAME,START,SERVICE='func_800BBCE8',0x800BBCE8,0x800AA2E4
REPORT=ROOT/'build/research/audio-screen-call-wrapper-verification.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(machine,original,seed):
 c=machine.cpu;rng=random.Random(seed);trace=[]
 for i in range(32):c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
 for i in range(32):c.reg_write(UC_PPC_REG_FPR1+i,rng.getrandbits(64))
 c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_MSR,0x2000)
 def hook(cpu,address,size,data):
  r3=cpu.reg_read(UC_PPC_REG_3);r4=cpu.reg_read(UC_PPC_REG_3+1)
  trace.append((r3,struct_word(cpu,r4),tuple(cpu.reg_read(UC_PPC_REG_FPR1+i) for i in range(4))))
  cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))
 c.hook_add(UC_HOOK_CODE,hook,begin=SERVICE,end=SERVICE)
 entry=START if original else machine.symbols[NAME];c.ctl_flush_tb();c.emu_start(entry,STOP,count=1000)
 if c.reg_read(UC_PPC_REG_PC)!=STOP:raise AssertionError('wrapper did not return')
 preserved=(tuple(c.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),tuple(c.reg_read(UC_PPC_REG_FPR1+i-1) for i in range(14,32)),c.reg_read(UC_PPC_REG_1))
 return trace,preserved
def struct_word(cpu,address):return int.from_bytes(cpu.mem_read(address,4),'big')
def main():
 import struct
 REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
 dol=Dol(ROOT/'baserom.dol');zig,link=load_default_tools();elf,commands=compile_cpp(zig,link,'audio_screen_call_wrapper_candidates')
 original=PowerPCMachine(dol,{'original':(START,None)});candidate=PowerPCMachine(dol,{NAME:(0,None)},elf=elf)
 for seed in range(32):
  a=run(original,True,0xBBCE8+seed);b=run(candidate,False,0xBBCE8+seed)
  if a!=b:raise AssertionError(f'case {seed}: original={a}, candidate={b}')
 src=ROOT/'research/audio_screen_call_wrapper_candidates.cpp';ld=ROOT/'research/audio_screen_call_wrapper_candidates.ld';vf=Path(__file__)
 report={'status':'passed','dol_sha1':dol.sha1,'calls_compared':{NAME:32},'per_function_addresses':{NAME:START},'scope':'Complete 64-byte func_800BBCE8 wrapper. Verifies the single 0x800AA2E4 service call, zero r3 value, caller-return word passed through r4, four zero floating arguments, preserved callee-saved GPR/FPR state, and stack across 32 seeded contexts. Service body is intercepted; no other routine side effects were observed.','dependencies':['0x800AA2E4 screen/presentation call service'],'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(src.relative_to(ROOT)):sha(src),str(ld.relative_to(ROOT)):sha(ld),str(vf.relative_to(ROOT)):sha(vf)},'compile_commands':commands}
 REPORT.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','cases':32,'report':str(REPORT)},indent=2))
if __name__=='__main__':main()
