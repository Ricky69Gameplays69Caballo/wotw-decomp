"""Verify the bounded record-name comparator against the original PowerPC DOL."""
import hashlib, json, os, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_800A0F1C", 0x800A0F1C
RECORD, CANDIDATE = 0x816A0000, 0x816A1000
REPORT = ROOT / "build/research/record-string-verification.json"

def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def build_candidate():
    zig,linker=load_default_tools(); out=ROOT/"build/research"; out.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","record-string-zig-global"),("ZIG_LOCAL_CACHE_DIR","record-string-zig-local")):
        cache=ROOT/"build"/name; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
    obj,elf=out/"record_string.o",out/"record_string.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-fno-pic","-ffunction-sections","-nostdlib","-c",str(ROOT/"research/record_string.cpp"),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/record_string.ld"),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def run_case(original,candidate,left,right):
    observed=[]
    for machine in (original,candidate):
        machine.cpu.mem_write(RECORD,bytes(0x40)); machine.cpu.mem_write(RECORD+8,left.ljust(32,b"\0")[:32])
        machine.cpu.mem_write(CANDIDATE,right)
        observed.append(machine.call(NAME,RECORD,CANDIDATE))
    if observed[0]!=observed[1]: raise AssertionError({"left":left,"right":right,"observed":observed})
    return observed[0]

def main():
    elf=build_candidate(); dol=Dol(ROOT/"baserom.dol")
    funcs={NAME:(ADDRESS,"gpr")}; original=PowerPCMachine(dol,funcs); candidate=PowerPCMachine(dol,funcs,elf=elf,use_original_symbols=True)
    cases=[]
    for length in range(0,36):
        left=b"L"*min(length,32)
        right=b"L"*length+b"\0"
        result=run_case(original,candidate,left,right)
        expected=int(length<=32)
        if result!=expected: raise AssertionError({"length":length,"result":result,"expected":expected})
        cases.append({"kind":"equal_length","length":length,"result":result})
    for index in range(32):
        left=bytearray(b"A"*32); right=bytearray(b"A"*33)
        left[index]=ord("B"); right[index]=ord("C")
        result=run_case(original,candidate,bytes(left),bytes(right))
        if result!=0: raise AssertionError({"kind":"mismatch","index":index,"result":result})
        cases.append({"kind":"mismatch","index":index,"result":result})
    for byte in (0x7f,0x80,0x81,0xff):
        left=bytes((byte,0)); right=bytes((byte,0))
        result=run_case(original,candidate,left,right)
        if result!=1: raise AssertionError({"kind":"signed_equal","byte":byte,"result":result})
        cases.append({"kind":"signed_equal","byte":byte,"result":result})
    files=("baserom.dol","research/record_string.cpp","research/record_string.ld","tools/verify_record_string.py","tools/ppc_harness.py","tools/dol.py")
    report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{p:sha256(ROOT/p) for p in files},"elf_path":"build/research/record_string.elf","elf_sha256":sha256(elf),"per_function":{"func_800A0F1C":len(cases)},"per_function_addresses":{"func_800A0F1C":ADDRESS},"cases":cases,"scope":"Original DOL and C candidate matched 72 cases: lengths around the 32-byte boundary, every mismatch position, and signed high-bit bytes."}
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"status":"passed","function":NAME,"comparisons":len(cases),"report":str(REPORT)},indent=2))

if __name__=="__main__": main()
