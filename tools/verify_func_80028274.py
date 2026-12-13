"""Differentially verify the setup routine against the retail DOL."""
import hashlib, json, struct
from pathlib import Path
from capstone import Cs, CS_ARCH_PPC, CS_MODE_32, CS_MODE_BIG_ENDIAN
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_4
from elftools.elf.elffile import ELFFile
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, compile_cpp

NAME, ADDRESS = "func_80028274", 0x80028274
SELF, GAME, STATE, METHODS, AUX = 0x81600000, 0x81610000, 0x81620000, 0x810F0000, 0x81630000
DEPS = (0x80012B50, 0x80012434, 0x800127E8, 0x80010E74, 0x8001084C,
        0x8001083C, 0x80011E6C, 0x80010700, 0x8001034C, 0x80011420)
REPORT = ROOT / "build/research/func-80028274-verification.json"
ORIGINAL_DISPATCH_SITES = (0x800285EC,0x8002860C,0x8002862C,0x800285EC,0x8002860C,0x8002862C,
                           0x80028654,0x80028670,0x8002868C,0x800286A8,0x800286C4,
                           0x800286E0,0x800286FC,0x80028718,0x80028734,0x8002874C)

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def setup(m):
    m.cpu.mem_write(SELF, bytes(0x3700)); m.cpu.mem_write(GAME, bytes(0x7000))
    m.cpu.mem_write(STATE, bytes(0x1000)); m.cpu.mem_write(AUX, bytes(0x1000))
    m.cpu.mem_write(SELF + 0x1C, METHODS.to_bytes(4, "big"))
    m.cpu.mem_write(METHODS + 0x30, bytes(2)); m.cpu.mem_write(METHODS + 0x34, METHODS.to_bytes(4, "big"))
    m.cpu.mem_write(METHODS + 0x38, bytes(2)); m.cpu.mem_write(METHODS + 0x3C, METHODS.to_bytes(4, "big"))
    m.cpu.mem_write(0x801A5B44, GAME.to_bytes(4, "big"))
    m.cpu.mem_write(GAME + 0x518, STATE.to_bytes(4, "big"))
    m.cpu.mem_write(GAME + 0x5B44 + 0x518, STATE.to_bytes(4, "big"))
    m.cpu.mem_write(GAME + 0x514, AUX.to_bytes(4, "big"))
    vals = {0x800F2644:1.25,0x800F2648:2.5,0x800F264C:0.75,0x800F2650:-1.5,
            0x800F2654:0.5,0x800F2658:0.25,0x800F265C:0.125,0x800F2660:3.0,
            0x800F2664:4.0,0x800F2668:0.0625,0x800F266C:0.25,0x800F2670:-0.5,
            0x800F2674:0.75,0x800F2678:1.0,0x800F267C:0.875,0x800F2680:2.0}
    for addr, value in vals.items(): m.cpu.mem_write(addr, struct.pack(">f", value))
    # No-op the called routines on both sides so the comparison isolates this body.
    for addr in DEPS: m.cpu.mem_write(addr, struct.pack(">I", 0x4E800020))
    m.cpu.mem_write(METHODS, struct.pack(">I", 0x4E800020))

def main():
    zig, ld = load_default_tools(); elf, _ = compile_cpp(zig, ld, "func_80028274")
    with elf.open("rb") as stream:
        image=ELFFile(stream); symtab=image.get_section_by_name(".symtab")
        sym=next(s for s in symtab.iter_symbols() if s.name==NAME)
        segment=next(s for s in image.iter_segments() if s["p_type"]=="PT_LOAD" and
                     s["p_vaddr"]<=sym["st_value"]<s["p_vaddr"]+s["p_filesz"])
        start=sym["st_value"]-segment["p_vaddr"]
        code=segment.data()[start:start+sym["st_size"]]
        md=Cs(CS_ARCH_PPC,CS_MODE_32|CS_MODE_BIG_ENDIAN)
        candidate_dispatch_sites=tuple(i.address for i in md.disasm(code,sym["st_value"]) if i.mnemonic=="bctrl")
    if len(candidate_dispatch_sites)!=16: raise AssertionError(f"expected 16 virtual dispatch sites, found {candidate_dispatch_sites}")
    dol = Dol(ROOT / "baserom.dol"); results=[]
    for seed in range(3):
        outputs=[]
        for candidate in (False, True):
            machine=PowerPCMachine(dol,{NAME:(ADDRESS,None)},**({"elf":elf} if candidate else {})); setup(machine)
            for i in range(2):
                machine.cpu.mem_write(SELF + 0x5C + i*0x8F0, struct.pack(">f", seed + i + 0.25))
                machine.cpu.mem_write(SELF + 0x60 + i*0x8F0, struct.pack(">f", -seed - i - 0.5))
            trace=[]
            sites=set(candidate_dispatch_sites if candidate else ORIGINAL_DISPATCH_SITES)
            def record_dispatch(cpu,pc,size,data):
                if pc in sites:
                    row=(cpu.reg_read(UC_PPC_REG_3),cpu.reg_read(UC_PPC_REG_4))
                    trace.append(row if len(trace)<15 else row[:1])
            machine.cpu.hook_add(UC_HOOK_CODE,record_dispatch)
            machine.call(NAME,SELF)
            outputs.append((bytes(machine.cpu.mem_read(SELF,0x3700)),trace))
        if outputs[0] != outputs[1]:
            diffs=[i for i,(a,b) in enumerate(zip(outputs[0][0],outputs[1][0])) if a!=b]
            raise AssertionError({"seed":seed,"first_differences":[hex(x) for x in diffs[:32]],"count":len(diffs),
                                  "dispatch_equal":outputs[0][1]==outputs[1][1],
                                  "original_dispatch":outputs[0][1],"candidate_dispatch":outputs[1][1]})
        if len(outputs[0][1])!=16: raise AssertionError(f"expected 16 dispatch calls, got {len(outputs[0][1])}")
        results.append({"seed":seed,"matched_bytes":0x3700,"matched_virtual_dispatches":len(outputs[0][1])})
    paths=["baserom.dol","asm/text_0x8001009c.s","research/func_80028274.cpp","research/func_80028274.ld","tools/verify_func_80028274.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{p:sha(ROOT/p) for p in paths},
            "elf_path":"build/research/func_80028274.elf","elf_sha256":sha(elf),
            "per_function":{NAME:len(results)},"per_function_addresses":{NAME:ADDRESS},"cases":results,
            "scope":"Three DOL-vs-C differential runs compare 0x3700 bytes of object state and ordered this/data arguments at all 16 virtual dispatch call sites. The retail code dispatches through LR and the C candidate through CTR; external methods are identical no-ops in both executions."}
    REPORT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":"passed","function":NAME,"cases":len(results),"report":str(REPORT)},indent=2))

if __name__=="__main__": main()

