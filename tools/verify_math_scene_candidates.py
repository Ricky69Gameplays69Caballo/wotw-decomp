"""Differentially verify the 72-byte display update wrapper."""
import hashlib, json, random, struct
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
    UC_PPC_REG_5, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME, START = "func_800A0ED4", 0x800A0ED4
STATE_SERVICE, UPDATE_SERVICE = 0x8009E36C, 0x800A087C
REPORT = ROOT / "build/research/math-scene-candidates-verification.json"
SOURCE = ROOT / "research/math_scene_candidates.cpp"
LINKER = ROOT / "research/math_scene_candidates.ld"
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def run(machine, original, seed):
    cpu=machine.cpu; rng=random.Random(seed); trace=[]
    for i in range(32): cpu.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_1,STACK); cpu.reg_write(UC_PPC_REG_LR,STOP); cpu.reg_write(UC_PPC_REG_MSR,0x2000)
    arg3,arg4=rng.getrandbits(32),rng.getrandbits(32)
    cpu.reg_write(UC_PPC_REG_3,arg3); cpu.reg_write(UC_PPC_REG_4,arg4)
    state_value=rng.getrandbits(32); helper_result=rng.getrandbits(32)
    def state_hook(uc,address,size,data):
        trace.append(("state",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),uc.reg_read(UC_PPC_REG_5)))
        uc.reg_write(UC_PPC_REG_3,state_value); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    def update_hook(uc,address,size,data):
        trace.append(("update",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),uc.reg_read(UC_PPC_REG_5)))
        uc.reg_write(UC_PPC_REG_3,helper_result); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    h1=cpu.hook_add(UC_HOOK_CODE,state_hook,begin=STATE_SERVICE,end=STATE_SERVICE)
    h2=cpu.hook_add(UC_HOOK_CODE,update_hook,begin=UPDATE_SERVICE,end=UPDATE_SERVICE)
    entry=START if original else machine.symbols[NAME]
    cpu.ctl_flush_tb(); cpu.emu_start(entry,STOP,count=500)
    if cpu.reg_read(UC_PPC_REG_PC)!=STOP: raise AssertionError(f"wrapper stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")
    result=(trace,tuple(cpu.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),cpu.reg_read(UC_PPC_REG_1),cpu.reg_read(UC_PPC_REG_3))
    cpu.hook_del(h1);cpu.hook_del(h2)
    return result
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol");zig,linker=load_default_tools();elf,commands=compile_cpp(zig,linker,"math_scene_candidates")
    original=PowerPCMachine(dol,{"original":(START,None)})
    candidate=PowerPCMachine(dol,{NAME:(0,None)},elf=elf)
    for seed in range(256):
        a=run(original,True,0xA0ED4+seed);b=run(candidate,False,0xA0ED4+seed)
        if a!=b: raise AssertionError(f"seed {seed}: original={a}, candidate={b}")
    report={"status":"passed","dol_sha1":dol.sha1,"calls_compared":{NAME:256},"per_function_addresses":{NAME:START},
      "scope":"Complete 72-byte wrapper. Compared both dependency calls, forwarded arguments, return propagation, callee-saved GPR state and stack in 256 seeded contexts. Both callees were intercepted identically.",
      "dependencies":["func_8009E36C (verified leaf)","func_800A087C (larger display update routine; intercepted)"],
      "elf_path":str(elf.relative_to(ROOT)),"elf_sha256":sha(elf),"source_sha256":{"baserom.dol":sha(ROOT/"baserom.dol"),str(SOURCE.relative_to(ROOT)):sha(SOURCE),str(LINKER.relative_to(ROOT)):sha(LINKER),str(Path(__file__).relative_to(ROOT)):sha(Path(__file__))},"compile_commands":commands}
    REPORT.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"status":"passed","cases":256,"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
