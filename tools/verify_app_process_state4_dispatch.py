"""Differentially verify APP_Process state-4 frontend-stage dispatch."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC

NAME, ORIGINAL_ENTRY, JOIN = "APP_ProcessState4DispatchPath__Fv", 0x8000D8D4, 0x8000F0E8
REPORT = ROOT / "build/research/app-process-state4-dispatch-verification.json"
GAME_PTR, GAME, FRONTEND = 0x801A5B44, 0x80100000, 0x80140000
SERVICES = {
    "func_80008BA0": (0x80008BA0, 1), "func_80009234": (0x80009234, 1),
    "InformNewGameFrame__13CEventManager": (0x8000371C, 1),
    "TIME_UpdateGameFrameCounter__Fv": (0x80029F08, 0),
}
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def build():
    zig, linker=load_default_tools(); out=ROOT/'build/research'; out.mkdir(parents=True,exist_ok=True)
    source=ROOT/'research/app_process_candidates.cpp'; obj=out/'app_process_candidates.o'; elf=out/'app_process_state4_dispatch.elf'; script=out/'app_process_state4_dispatch.ld'
    script.write_text('SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n'+'\n'.join(f'PROVIDE({n} = 0x{a:08X});' for n,(a,_) in SERVICES.items())+'\n',encoding='utf-8')
    env=os.environ.copy()
    for key,leaf in (("ZIG_GLOBAL_CACHE_DIR","app-process-state4-zig-global-cache"),("ZIG_LOCAL_CACHE_DIR","app-process-state4-zig-local-cache")):
        cache=ROOT/'build'/leaf; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
    cc=[str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/'include'),"-c",str(source),"-o",str(obj)]
    ld=[str(linker),"-m","elf32ppc","-T",str(script),"--unresolved-symbols=ignore-all",str(obj),"-o",str(elf)]
    subprocess.run(cc,cwd=ROOT,env=env,check=True); subprocess.run(ld,cwd=ROOT,check=True)
    versions={"zig":subprocess.run([str(zig),"version"],capture_output=True,text=True,check=True).stdout.strip(),"linker":subprocess.run([str(linker),"--version"],capture_output=True,text=True,check=True).stdout.splitlines()[0]}
    return source,obj,elf,script,cc,ld,versions
def fixture(transition, mask, n):
    rng=random.Random(0xDDF4+n)
    return {
        GAME_PTR:struct.pack('>I',GAME), 0x800FC1F0:struct.pack('>I',0x80141000),
        0x800FC218:struct.pack('>I',0x80142000), GAME+0x500:struct.pack('>I',mask),
        GAME+0x2D884:struct.pack('>I',0x80143000), GAME+0x518:struct.pack('>I',FRONTEND),
        0x80194BB8:bytes((4,4,rng.randrange(256),transition,rng.randrange(256))),
        FRONTEND+0x433:bytes((rng.randrange(256),rng.randrange(256))),
        FRONTEND+0x430:bytes(rng.getrandbits(8) for _ in range(0x100)),
    }
class Runner:
    def __init__(self,machine,original):
        self.machine,self.cpu,self.original,self.trace=machine,machine.cpu,original,[]
        for name,(addr,count) in SERVICES.items():
            def hook(uc,pc,size,user,label=name,target=addr,n=count,runner=self):
                if pc==target: runner.trace.append((label,tuple(uc.reg_read(UC_PPC_REG_0+3+i) for i in range(n))))
            self.cpu.hook_add(UC_HOOK_CODE,hook)
        if original: self.cpu.hook_add(UC_HOOK_CODE,self.stop_hook)
    def stop_hook(self,uc,pc,size,user):
        if pc==JOIN: uc.emu_stop()
    def run(self,initial):
        cpu=self.cpu; self.trace.clear()
        for i in range(32): cpu.reg_write(UC_PPC_REG_0+i,0)
        cpu.reg_write(UC_PPC_REG_1,STACK); cpu.reg_write(UC_PPC_REG_LR,STOP); cpu.reg_write(UC_PPC_REG_MSR,0x2000)
        for address,value in initial.items(): cpu.mem_write(address,value)
        for address,_ in SERVICES.values(): cpu.mem_write(address,struct.pack('>I',0x4E800020))
        cpu.ctl_flush_tb(); start=ORIGINAL_ENTRY if self.original else self.machine.symbols[NAME]
        cpu.emu_start(start,STOP,count=100000)
        target=JOIN if self.original else STOP
        if cpu.reg_read(UC_PPC_REG_PC)!=target: raise AssertionError(f"stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}; expected {target:#x}")
        expected_sp=STACK-0x108 if self.original else STACK
        if cpu.reg_read(UC_PPC_REG_1)!=expected_sp: raise AssertionError("stack boundary mismatch")
        return list(self.trace)
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',encoding='utf-8')
    source,obj,elf,script,cc,ld,versions=build(); dol_path=ROOT/'baserom.dol'; dol=Dol(dol_path)
    om=PowerPCMachine(dol,{NAME:(ORIGINAL_ENTRY,None)}); cm=PowerPCMachine(dol,{NAME:(ORIGINAL_ENTRY,None)},elf=elf)
    orig,cand=Runner(om,True),Runner(cm,False)
    cases=[]; rng=random.Random(0xDDF4)
    transitions=list(range(256))+[rng.randrange(256) for _ in range(256)]
    for n,transition in enumerate(transitions):
        mask=(0,0x100)[n&1]; initial=fixture(transition,mask,n)
        expected=orig.run(initial); actual=cand.run(initial)
        if expected!=actual: raise AssertionError(f"trace mismatch transition={transition:#x}: {expected!r} != {actual!r}")
        og=bytes(orig.cpu.mem_read(GAME,0x2D900)); cg=bytes(cand.cpu.mem_read(GAME,0x2D900))
        os_=bytes(orig.cpu.mem_read(0x80194BB8,5)); cs=bytes(cand.cpu.mem_read(0x80194BB8,5))
        of=bytes(orig.cpu.mem_read(FRONTEND,0x600)); cf=bytes(cand.cpu.mem_read(FRONTEND,0x600))
        if og!=cg or os_!=cs or of!=cf: raise AssertionError(f"memory mismatch transition={transition:#x}")
        state=5 if transition==0 else 2; stage=14 if transition==0 else 6
        if os_[0]!=state or of[0x433]!=0 or of[0x434]!=stage: raise AssertionError(f"state/stage mismatch transition={transition:#x}")
        cases.append({"transition_byte":transition,"frame_mask":mask,"application_state":state,"frontend_stage":0,"frontend_substage":stage,"service_trace":expected})
    report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{"baserom.dol":sha(dol_path),"research/app_process_candidates.cpp":sha(source),"tools/verify_app_process_state4_dispatch.py":sha(Path(__file__)),"build/research/app_process_state4_dispatch.ld":sha(script)},"elf_path":"build/research/app_process_state4_dispatch.elf","elf_sha256":sha(elf),"object_path":"build/research/app_process_candidates.o","object_sha256":sha(obj),"candidate_symbol":NAME,"address":f"0x{ORIGINAL_ENTRY:08X}","cases":len(cases),"compile_command":cc,"link_command":ld,"tool_versions":versions,"dependency_doubles":{n:{"address":f"0x{a:08X}","behavior":"records arguments and returns"} for n,(a,_) in SERVICES.items()},"scope":"APP_Process state-4 transition byte dispatch at 0x8000DDF4-0x8000DE54 after the common frame preamble; exhaustive 256 byte values plus 256 deterministic repeats crossed with frame-mask clear/set. Compares service order/arguments, game/global/frontend memory, transition states, stages, and stack boundary. Dependency bodies are return-only hooks outside this path claim."}
    REPORT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8'); print(json.dumps({"status":"passed","cases":len(cases),"report":str(REPORT)},indent=2))
if __name__=='__main__': main()
