"""Differentially verify the one-time constructor guard."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools
from elftools.elf.elffile import ELFFile
from unicorn.ppc_const import UC_PPC_REG_1

NAME,ADDRESS="__main",0x80086BB8
TABLE,GUARD,TRACE_COUNT,TRACE_LOG=0x800EEAC0,0x801ED5C4,0x81602000,0x81602100
zig,linker=load_default_tools(); env=os.environ.copy()
for key,name in (("ZIG_GLOBAL_CACHE_DIR","experiment-main-guard-global"),("ZIG_LOCAL_CACHE_DIR","experiment-main-guard-local")):
    cache=ROOT/"build"/name; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
def compile_obj(source,out):
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-fno-builtin","-nostdlib","-c",str(ROOT/source),"-o",str(ROOT/out)],cwd=ROOT,env=env,check=True)
obj,stub_obj,elf=ROOT/"build/research/main_guard.o",ROOT/"build/research/main_guard_test_stubs.o",ROOT/"build/research/main_guard.elf"
compile_obj("research/main_guard_candidates.cpp","build/research/main_guard.o")
compile_obj("research/main_guard_test_stubs.cpp","build/research/main_guard_test_stubs.o")
subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/main_guard_test.ld"),"-u",NAME,*sum((['-u',f"ctor_stub_{i}"] for i in range(4)),[]),str(obj),str(stub_obj),"-o",str(elf)],cwd=ROOT,check=True)
with elf.open("rb") as f:
    symbols=ELFFile(f).get_section_by_name(".symtab")
    ctors={i:symbols.get_symbol_by_name(f"ctor_stub_{i}")[0]["st_value"] for i in range(4)}
dol=Dol(ROOT/"baserom.dol")
fixtures=[(0,0,[]),(1,3,[0,1,2]),(0,0xFFFFFFFF,[2,0,1]),(7,2,[3,1])]
for case,(guard,header,entries) in enumerate(fixtures):
    table=[header]+[ctors[i] for i in entries]
    if header==0xFFFFFFFF: table.append(0)
    table += [0]*max(0,12-len(table)); outcomes=[]
    for candidate in (False,True):
        machine=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf,use_original_symbols=not candidate)
        machine.cpu.mem_write(TABLE,b"".join((x&0xFFFFFFFF).to_bytes(4,"big") for x in table))
        machine.cpu.mem_write(GUARD,(guard&0xFFFFFFFF).to_bytes(4,"big"))
        machine.cpu.mem_write(TRACE_COUNT,b"\0"*4); machine.cpu.mem_write(TRACE_LOG,b"\0"*32)
        machine.call(NAME)
        count=int.from_bytes(machine.cpu.mem_read(TRACE_COUNT,4),"big")
        trace=[int.from_bytes(machine.cpu.mem_read(TRACE_LOG+4*i,4),"big") for i in range(min(count,8))]
        outcomes.append((int.from_bytes(machine.cpu.mem_read(GUARD,4),"big"),trace,machine.cpu.reg_read(UC_PPC_REG_1)))
    if outcomes[0]!=outcomes[1]:
        print(json.dumps({"status":"failed","case":case,"guard":guard,"header":header,"entries":entries,"original":outcomes[0],"candidate":outcomes[1]})); raise SystemExit(1)
tracked=[ROOT/"research/main_guard_candidates.cpp",ROOT/"research/main_guard_test_stubs.cpp",ROOT/"research/main_guard_test.ld",ROOT/"tools/experiment_main_guard.py"]
report={"status":"passed","suite":"main_guard","cases":len(fixtures),"calls_compared":{"__main":len(fixtures)},"per_function_addresses":{"__main":ADDRESS},"comparison":"guard update, first-call constructor sequence, repeated-call suppression, and restored stack on counted and sentinel tables","source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/main_guard.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
(ROOT/"build/research/main-guard-verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"status":"passed","cases":len(fixtures),"report":"build/research/main-guard-verification.json"}))
