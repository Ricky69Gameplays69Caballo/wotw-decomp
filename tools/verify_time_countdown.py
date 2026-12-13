"""Differentially verify the countdown formatter against the original DOL."""
import hashlib, json, os, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "TIME_GetCountdownTimeString__FPci", 0x80029FFC
FPS, TICKS, BUFFER, RECORDER = 0x800FC960, 0x801740E0, 0x816A0000, 0x816A1000
SPRINTF = 0x800825F8
REPORT = ROOT / "build/research/time-countdown-verification.json"

def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def build_candidate():
    zig,linker=load_default_tools(); out=ROOT/"build/research"; out.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","time-countdown-zig-global"),("ZIG_LOCAL_CACHE_DIR","time-countdown-zig-local")):
        cache=ROOT/"build"/name; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
    obj,elf=out/"time_countdown.o",out/"time_countdown.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-fno-pic","-ffunction-sections","-nostdlib","-c",str(ROOT/"research/time_countdown.cpp"),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/time_countdown.ld"),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def install_sprintf_stub(machine):
    words=(0x3CC0816A,0x60C61000,0x90660000,0x90860004,0x90A60008,0x38600000,0x4E800020)
    machine.cpu.mem_write(SPRINTF,__import__("struct").pack(">7I",*words))

def main():
    elf=build_candidate(); dol=Dol(ROOT/"baserom.dol")
    functions={NAME:(ADDRESS,"gpr")}
    original=PowerPCMachine(dol,functions); candidate=PowerPCMachine(dol,functions,elf=elf,use_original_symbols=True)
    scenarios=[(fps,seconds,ticks) for fps in (1,30,60) for seconds,ticks in ((-1,0),(0,0),(1,0),(1,fps-1),(1,fps),(1,fps+1),(5,2*fps),(5,5*fps),(5,5*fps+1),(123,60*fps))]
    scenarios.extend(((30,-2,0),(30,0xffffffff,0),(60,10,0xffffffff)))
    cases=[]
    for fps,seconds,ticks in scenarios:
        results=[]
        for machine in (original,candidate):
            machine.cpu.mem_write(FPS,(fps&0xffffffff).to_bytes(4,"big"))
            machine.cpu.mem_write(TICKS,(ticks&0xffffffff).to_bytes(4,"big"))
            machine.cpu.mem_write(BUFFER,bytes([0xcc])*32)
            machine.cpu.mem_write(RECORDER,bytes(12))
            install_sprintf_stub(machine)
            result=machine.call(NAME,BUFFER,seconds)
            args=tuple(int.from_bytes(machine.cpu.mem_read(RECORDER+i*4,4),"big") for i in range(3))
            results.append((result,args))
        if results[0]!=results[1]: raise AssertionError({"input":(fps,seconds,ticks),"observed":results})
        signed_seconds=((seconds+0x80000000)&0xffffffff)-0x80000000
        if signed_seconds == -1:
            expected=(0,(BUFFER,0x800F26E4,0))
        else:
            target=((signed_seconds&0xffffffff)*fps)&0xffffffff
            expired=int(ticks>target)
            remaining=0 if expired else target-ticks
            display=(remaining//fps)&0xffffffff
            if display>=0x80000000: display-=0x100000000
            expected=(expired,(BUFFER,0x800F26D0,display&0xffffffff))
        if results[0]!=expected: raise AssertionError({"input":(fps,seconds,ticks),"observed":results[0],"expected":expected})
        cases.append({"fps":fps,"seconds":seconds,"ticks":ticks,"expired":results[0][0],"format_address":hex(results[0][1][1]),"formatted_value":results[0][1][2]})
    files=("baserom.dol","research/time_countdown.cpp","research/time_countdown.ld","tools/verify_time_countdown.py","tools/ppc_harness.py","tools/dol.py")
    report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{p:sha256(ROOT/p) for p in files},"elf_path":"build/research/time_countdown.elf","elf_sha256":sha256(elf),"per_function":{"TIME_GetCountdownTimeString__FPci":len(cases)},"per_function_addresses":{"TIME_GetCountdownTimeString__FPci":ADDRESS},"cases":cases,"scope":"Original DOL and C candidate matched 33 cases across three frame rates, the -1 sentinel, expiration boundaries, and unsigned arithmetic edges. Both use a shared sprintf recorder stub; assertions cover return value, selected original format string, and formatted integer argument."}
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"status":"passed","function":NAME,"comparisons":len(cases),"report":str(REPORT)},indent=2))

if __name__=="__main__": main()
