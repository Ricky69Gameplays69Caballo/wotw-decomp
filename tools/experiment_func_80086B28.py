"""Compare constructor-table traversal against the original DOL."""
import hashlib,json,os,subprocess
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools
from elftools.elf.elffile import ELFFile
from unicorn.ppc_const import UC_PPC_REG_1

NAME,ADDRESS,ELF_BASE="func_80086B28",0x80086B28,0x810C0000
TABLE,TRACE_COUNT,TRACE_LOG=0x800EEAC0,0x81602000,0x81602100
zig,linker=load_default_tools(); env=os.environ.copy()
for key,name in (("ZIG_GLOBAL_CACHE_DIR","experiment-86b28-global"),("ZIG_LOCAL_CACHE_DIR","experiment-86b28-local")):
    cache=ROOT/"build"/name; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
obj,elf=ROOT/"build/research/func_80086B28.o",ROOT/"build/research/func_80086B28.elf"
subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-fno-builtin","-nostdlib","-c",str(ROOT/"research/func_80086B28_candidates.cpp"),"-o",str(obj)],cwd=ROOT,env=env,check=True)
subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/func_80086B28_test.ld"),"-u",NAME,*sum((['-u',f"ctor_stub_{i}"] for i in range(8)),[]),str(obj),"-o",str(elf)],cwd=ROOT,check=True)
with elf.open("rb") as f:
    symtab=ELFFile(f).get_section_by_name(".symtab")
    ctor={i:symtab.get_symbol_by_name(f"ctor_stub_{i}")[0]["st_value"] for i in range(8)}
dol=Dol(ROOT/"baserom.dol")
fixtures=[]
for n in range(9):
    order=list(range(n)); fixtures.append((n,order,False))
    fixtures.append((0xFFFFFFFF,order,True))
fixtures += [(0,[7,2,5,1],False),(0xFFFFFFFF,[4,0,6,3],True)]
for case,(header,order,sentinel_mode) in enumerate(fixtures):
    table=[header]+[ctor[i] for i in order]
    if sentinel_mode: table.append(0)
    table += [0]*max(0,16-len(table))
    outcomes=[]
    for candidate in (False,True):
        machine=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf,use_original_symbols=not candidate)
        machine.cpu.mem_write(TABLE,b"".join((x&0xFFFFFFFF).to_bytes(4,"big") for x in table))
        machine.cpu.mem_write(TRACE_COUNT,b"\0"*4); machine.cpu.mem_write(TRACE_LOG,b"\0"*64)
        machine.call(NAME)
        n=int.from_bytes(machine.cpu.mem_read(TRACE_COUNT,4),"big")
        trace=[int.from_bytes(machine.cpu.mem_read(TRACE_LOG+4*i,4),"big") for i in range(min(n,16))]
        outcomes.append((trace,machine.cpu.reg_read(UC_PPC_REG_1)))
    if outcomes[0]!=outcomes[1]:
        print(json.dumps({"status":"failed","case":case,"header":header,"order":order,"sentinel":sentinel_mode,"original":outcomes[0],"candidate":outcomes[1]})); raise SystemExit(1)
tracked=[ROOT/"research/func_80086B28_candidates.cpp",ROOT/"research/func_80086B28_test.ld",ROOT/"tools/experiment_func_80086B28.py"]
report={"status":"passed","suite":NAME,"cases":len(fixtures),"calls_compared":{NAME:len(fixtures)},"per_function_addresses":{NAME:ADDRESS},"comparison":"constructor call order and restored stack across empty, counted, sentinel-terminated, and mixed-order tables using shared call-recording stubs","source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_80086B28.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
(ROOT/"build/research/func-80086B28-verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"status":"passed","cases":len(fixtures),"report":"build/research/func-80086B28-verification.json"}))
