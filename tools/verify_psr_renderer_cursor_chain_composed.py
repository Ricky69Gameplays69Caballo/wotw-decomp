"""End-to-end DOL differential for the recovered PSR cursor/parser/decoder chain."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_13,
    UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER,
    UC_PPC_REG_FPSCR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME, ADDRESS = "func_800B1EC4", 0x800B1EC4
ALLOC_ERROR, MEMCPY = 0x800B9E08, 0x800827D0
MEM, MEM_SIZE = 0x81700000, 0x40000
CURSOR, OBJECT, ENTRY_ARRAY = MEM+0x1000, MEM+0x2000, MEM+0x3000
ENTRY_DESC, COMMANDS, INPUTS = MEM+0x4000, MEM+0x5000, MEM+0x6000
EXISTING_NODE, EXISTING_RECORDS, OLD_TAIL = MEM+0x8000, MEM+0x9000, MEM+0xA000
HEAP_BASE = MEM+0x20000
GLOBAL_USED, GLOBAL_BASE, GLOBAL_TAIL, GLOBAL_LIMIT = 0x80188654, 0x80188650, 0x80188658, 0x801888F0
SOURCES = [ROOT/"research/psr_renderer_cursor_advance_candidate.cpp",
           ROOT/"research/psr_renderer_cursor_parser_candidate.cpp",
           ROOT/"research/psr_renderer_record_decode_candidate.cpp"]
LINKER_SCRIPT = ROOT/"research/psr_renderer_cursor_chain_composed.ld"
REPORT = ROOT/"build/research/psr-renderer-cursor-chain-composed-verification.json"

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR","psr-cursor-chain-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR","psr-cursor-chain-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    objects=[]
    for tag,source in zip(("advance","parser","decoder"),SOURCES):
        obj=ROOT/"build/research"/f"psr_cursor_chain_{tag}.o"
        subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffunction-sections",
            "-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off",
            "-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),
            "-c",str(source),"-o",str(obj)],cwd=ROOT,env=env,check=True)
        objects.append(obj)
    elf=ROOT/"build/research/psr_renderer_cursor_chain_composed.elf"
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER_SCRIPT),"--gc-sections","-u",NAME,
        *map(str,objects),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,commands,flags,existing,used,limit,tail,count=4,initial_index=0,array_present=True):
    machine=PowerPCMachine(dol,{NAME:(ADDRESS,None)},elf=elf if candidate else None)
    cpu,rng=machine.cpu,random.Random(seed)
    for i in range(32): cpu.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): cpu.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    cpu.reg_write(UC_PPC_REG_1,STACK); cpu.reg_write(UC_PPC_REG_2,0x802713A0)
    cpu.reg_write(UC_PPC_REG_13,0x802613A0); cpu.reg_write(UC_PPC_REG_3,CURSOR)
    cpu.reg_write(UC_PPC_REG_LR,STOP); cpu.reg_write(UC_PPC_REG_CR,rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32)); cpu.reg_write(UC_PPC_REG_XER,rng.getrandbits(32))
    cpu.reg_write(UC_PPC_REG_FPSCR,0); cpu.reg_write(UC_PPC_REG_MSR,0x2000)
    cpu.mem_write(MEM,bytes(rng.randbytes(MEM_SIZE)))
    cpu.mem_write(CURSOR+0x0C,struct.pack(">I",initial_index&0xffffffff)); cpu.mem_write(CURSOR+0x10,struct.pack(">I",OBJECT))
    cpu.mem_write(CURSOR+0x18,struct.pack(">I",flags&0xffffffff))
    cpu.mem_write(OBJECT+0x20,struct.pack(">I",ENTRY_ARRAY if array_present else 0)); cpu.mem_write(OBJECT+0x24,struct.pack(">I",count&0xffffffff))
    # Initialize every mapped parser entry used by the boundary fixtures.
    for entry_index in range(8):
        slot=ENTRY_ARRAY+entry_index*0x18
        cpu.mem_write(slot,struct.pack(">I",ENTRY_DESC)); cpu.mem_write(slot+4,struct.pack(">I",EXISTING_NODE if existing else 0))
    cpu.mem_write(ENTRY_DESC+8,struct.pack(">I",INPUTS)); cpu.mem_write(ENTRY_DESC+0x0C,struct.pack(">I",COMMANDS))
    for i,command in enumerate(commands):
        stride=6 if command==9 else 4; payload=MEM+0xC000+i*0x100
        cpu.mem_write(COMMANDS+i*8,struct.pack(">II",command,0))
        cpu.mem_write(INPUTS+i*8,struct.pack(">BBHI",stride,0,1,payload))
        cpu.mem_write(payload,bytes((seed+i+j)&0xff for j in range(stride)))
    cpu.mem_write(COMMANDS+len(commands)*8,struct.pack(">II",0xff,0)); cpu.mem_write(INPUTS+len(commands)*8,bytes(8))
    cpu.mem_write(GLOBAL_BASE,struct.pack(">I",HEAP_BASE)); cpu.mem_write(GLOBAL_USED,struct.pack(">I",used&0xffffffff))
    cpu.mem_write(GLOBAL_TAIL,struct.pack(">I",OLD_TAIL if tail else 0)); cpu.mem_write(GLOBAL_LIMIT,struct.pack(">I",limit&0xffffffff))
    cpu.mem_write(OLD_TAIL,bytes(0x24))
    if existing:
        cpu.mem_write(EXISTING_NODE,bytes(0x20)); cpu.mem_write(EXISTING_NODE+0x0C,struct.pack(">I",EXISTING_RECORDS))
        cpu.mem_write(EXISTING_RECORDS,bytes(max(16,len(commands)*16)))
    calls={"memcpy":[],"alloc_error":[],"report":[]}
    def dependency(uc,address,size,user):
        if address==MEMCPY:
            dst,src,n=(uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),uc.reg_read(UC_PPC_REG_5))
            data=bytes(uc.mem_read(src,n)) if n else b""; calls["memcpy"].append((dst,src,n,data))
            if n: uc.mem_write(dst,data)
            uc.reg_write(UC_PPC_REG_3,dst)
        elif address==ALLOC_ERROR: calls["alloc_error"].append(uc.reg_read(UC_PPC_REG_3))
        else:
            cur,msg=uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)
            calls["report"].append((cur,msg,bytes(uc.mem_read(cur+0x1C,0x24))))
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    for address in (MEMCPY,ALLOC_ERROR,0x800B1B50): cpu.hook_add(UC_HOOK_CODE,dependency,begin=address,end=address)
    cpu.emu_start(machine.symbols[NAME] if candidate else ADDRESS,STOP,count=200000)
    return (bytes(cpu.mem_read(MEM,MEM_SIZE)),bytes(cpu.mem_read(GLOBAL_BASE,12)),bytes(cpu.mem_read(GLOBAL_LIMIT,4)),calls,
        cpu.reg_read(UC_PPC_REG_3),tuple(cpu.reg_read(UC_PPC_REG_0+i) for i in range(14,32)),
        tuple(cpu.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),
        tuple(cpu.reg_read(r) for r in (UC_PPC_REG_1,UC_PPC_REG_2,UC_PPC_REG_13,UC_PPC_REG_LR)))

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol,elf=Dol(ROOT/"baserom.dol"),build(); scenarios=[]; rng=random.Random(0xB1EC41BE0)
    commands=[0x0B,0x0D,9]
    # Full chain scenarios select entry 1 and exercise command/flag/node/allocator variations.
    for flags in (0,1,2,4,7):
        for existing in (False,True):
            for fail in (False,True):
                for tokens in (commands,[0x0B],[0x0D],[9],[4,0x0B,0x0D,9]):
                    used=rng.choice((0,0x10,0x40)); alloc=len(tokens)*16+16
                    scenarios.append((tokens,flags,existing,used,used if fail else used+alloc+0x1000,bool(rng.getrandbits(1)),4,0,True))
    # Cursor gates and end-of-entry conditions must avoid entering the parser.
    for count,index,present in ((0,0,True),(1,0,True),(2,1,True),(4,0,False),(0xffffffff,0xfffffffe,True)):
        scenarios.append((commands,7,False,0,0x10000,False,count,index,present))
    for _ in range(100):
        tokens=[rng.choice((0,1,4,9,0x0b,0x0d,0x20)) for _ in range(rng.randrange(8))]
        count=rng.choice((0,1,2,4,8)); index=rng.choice((0,1,3,7,0xfffffffe))
        scenarios.append((tokens,rng.getrandbits(3),bool(rng.getrandbits(1)),rng.randrange(0x80),0x10000,bool(rng.getrandbits(1)),count,index,True))
    for i,case in enumerate(scenarios):
        tokens,flags,existing,used,limit,tail,count,index,present=case; seed=0xB1EC40000+i
        try:
            ref=execute(dol,elf,False,seed,tokens,flags,existing,used,limit,tail,count,index,present)
            cand=execute(dol,elf,True,seed,tokens,flags,existing,used,limit,tail,count,index,present)
        except Exception as exc:
            raise RuntimeError({"case":i,"inputs":case}) from exc
        if ref!=cand:
            raise AssertionError({"case":i,"inputs":case,"equal_parts":[a==b for a,b in zip(ref,cand)],"calls":(ref[3],cand[3])})
    tracked=SOURCES+[LINKER_SCRIPT,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    report={"status":"passed","name":NAME,"address":ADDRESS,"size":148,"cases":len(scenarios),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(scenarios)},"per_function_addresses":{NAME:ADDRESS},
        "composed_candidates":["func_800B1C78","func_800B1BE0"],
        "dependencies":["All three renderer cursor routines execute as candidate C/C++ in the candidate run and from pristine DOL in the reference; allocator func_800B1AA8 executes from DOL in both; memcpy effects, diagnostics and allocator error helper are modeled identically"],
        "scope":"Cursor count/array gates and index advance/reset, descriptor parser allocation and command/flag checks, payload decode/allocation/copy, whole-memory/global changes, return values and ABI-preserved state. Allocator/memcpy/diagnostic helper internals are excluded.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/psr_renderer_cursor_chain_composed.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n"); print(f"PASS: {len(scenarios)} end-to-end pristine-DOL renderer cursor-chain comparisons")

if __name__=="__main__": main()
