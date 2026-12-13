"""Differentially verify two fixed-parameter frontend wrappers."""
import hashlib, json, struct
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, compile_cpp
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4

FUNCTIONS={"func_800BBE8C":0x800BBE8C,"func_800BBEB8":0x800BBEB8}
HELPER=0x800BBDEC; RESULTS=(0,1,0x1234,0xFFFFFFFF)
REPORT=ROOT/"build/research/ui-fixed-parameter-wrappers-verification.json"

def sha(p):return hashlib.sha256((ROOT/p).read_bytes()).hexdigest()

def main():
    zig,ld=load_default_tools();elf,_=compile_cpp(zig,ld,"ui_fixed_parameter_wrappers")
    dol=Dol(ROOT/"baserom.dol");cases=[]
    functions={name:(address,"gpr") for name,address in FUNCTIONS.items()}
    for name,address in FUNCTIONS.items():
        for value in RESULTS:
            pairs=[]
            for candidate in (False,True):
                m=PowerPCMachine(dol,functions,**({"elf":elf} if candidate else {}))
                calls=[]
                def helper(cpu,pc,size,data):
                    if pc==HELPER:calls.append((cpu.reg_read(UC_PPC_REG_3),cpu.reg_read(UC_PPC_REG_4)))
                m.cpu.hook_add(UC_HOOK_CODE,helper)
                m.cpu.mem_write(HELPER,struct.pack(">II",0x38600000|(value&0xffff),0x4E800020))
                m.cpu.ctl_flush_tb()
                result=m.call(name)
                pairs.append({"result":result,"calls":calls,"stack":m.cpu.reg_read(UC_PPC_REG_1)})
            expected_mode=1 if name=="func_800BBE8C" else 0
            if pairs[0]!=pairs[1] or pairs[0]["calls"]!=[(expected_mode,0xFFFF)] or pairs[0]["result"]!=value:
                raise AssertionError({"function":name,"helper_return":hex(value),"original_candidate":pairs})
            cases.append({"function":name,"helper_return":value,"mode":expected_mode,"mask":0xFFFF})
    paths=("baserom.dol","asm/text_0x800a3b3c.s","research/ui_fixed_parameter_wrappers.cpp",
           "research/ui_fixed_parameter_wrappers.ld","tools/verify_ui_fixed_parameter_wrappers.py")
    report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{p:sha(p) for p in paths},
            "elf_path":"build/research/ui_fixed_parameter_wrappers.elf",
            "elf_sha256":hashlib.sha256((ROOT/"build/research/ui_fixed_parameter_wrappers.elf").read_bytes()).hexdigest(),
            "per_function":{name:len(RESULTS) for name in FUNCTIONS},"per_function_addresses":FUNCTIONS,
            "cases":cases,"scope":"Eight DOL-vs-C cases verify both fixed modes, mask forwarding, helper return propagation, and restored stack pointer with the identical scripted helper in each run."}
    REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":"passed","functions":len(FUNCTIONS),"cases":len(cases),"report":str(REPORT)},indent=2))

if __name__=="__main__":main()
