"""Differentially verify two UI buffer dispatch wrappers."""
import hashlib,json,struct
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools,compile_cpp
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1,UC_PPC_REG_3,UC_PPC_REG_4

FUNCTIONS={"func_800C22B8":(0x800C22B8,0x800CCDA0),"func_800C22E4":(0x800C22E4,0x800CCDF4)}
POINTERS=(0,0x81610000);COUNTS=(0,1,0x1234,0x80000000)
REPORT=ROOT/"build/research/buffer-dispatch-wrappers-verification.json"
def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()

def main():
    zig,ld=load_default_tools();elf,_=compile_cpp(zig,ld,"buffer_dispatch_wrappers")
    dol=Dol(ROOT/"baserom.dol");cases=[]
    fnmap={name:(address,None) for name,(address,helper) in FUNCTIONS.items()}
    for name,(address,helper) in FUNCTIONS.items():
        for pointer in POINTERS:
            for count in COUNTS:
                results=[]
                for candidate in (False,True):
                    m=PowerPCMachine(dol,fnmap,**({"elf":elf} if candidate else {}));calls=[]
                    m.cpu.mem_write(helper,struct.pack(">I",0x4E800020))
                    def trace(cpu,pc,size,data):
                        if pc==helper:calls.append((cpu.reg_read(UC_PPC_REG_3),cpu.reg_read(UC_PPC_REG_4)))
                    m.cpu.hook_add(UC_HOOK_CODE,trace);m.cpu.ctl_flush_tb()
                    m.call(name,pointer,count)
                    results.append({"calls":calls,"stack":m.cpu.reg_read(UC_PPC_REG_1)})
                expected=[] if pointer==0 else [(pointer,(count*2)&0xFFFFFFFF)]
                if results[0]!=results[1] or results[0]["calls"]!=expected or results[0]["stack"]!=0x81FFF000:
                    raise AssertionError({"function":name,"pointer":hex(pointer),"count":hex(count),"results":results,"expected_calls":expected})
                cases.append({"function":name,"pointer":pointer,"element_count":count,"helper_calls":len(expected)})
    paths=("baserom.dol","asm/text_0x800a3b3c.s","research/buffer_dispatch_wrappers.cpp",
           "research/buffer_dispatch_wrappers.ld","tools/verify_buffer_dispatch_wrappers.py")
    report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{p:sha(p) for p in paths},
      "elf_path":"build/research/buffer_dispatch_wrappers.elf",
      "elf_sha256":hashlib.sha256((ROOT/"build/research/buffer_dispatch_wrappers.elf").read_bytes()).hexdigest(),
      "per_function":{name:len(POINTERS)*len(COUNTS) for name in FUNCTIONS},
      "per_function_addresses":{name:pair[0] for name,pair in FUNCTIONS.items()},"cases":cases,
      "scope":"Sixteen DOL-vs-C cases verify null and non-null paths, doubled 32-bit element counts including wraparound, exact target helper and arguments, and stack restoration."}
    REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":"passed","functions":len(FUNCTIONS),"cases":len(cases),"report":str(REPORT)},indent=2))
if __name__=="__main__":main()
