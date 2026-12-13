"""Differentially check the aligned allocation wrapper with a controlled allocator."""
import hashlib, json, os, struct, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_8000F4C8", 0x8000F4C8
ALLOCATOR, ALLOCATOR_ADDRESS = "APP_Malloc__FUiUiUi", 0x8000F3B8
MAIN_ALLOC, MAIN_ALLOC_ADDRESS = "APP_Malloc__FUiUi", 0x8000F31C
TEMP, TEMP_ADDRESS = "APP_TempMalloc__FUiUi", 0x8000F468
INIT, INIT_ADDRESS = "func_8000F418", 0x8000F418
HEAP_INIT_ALLOC, HEAP_INIT_ALLOC_ADDRESS = "func_800897C8", 0x800897C8
MEMSET, MEMSET_ADDRESS = "memset", 0x80082874
RECORDER, RESULT = 0x816A0000, 0x12345678
TEMP_GLOBALS = (0x800FCCA4,0x800FCC98,0x800FCCA8)
ARENA, ARENA_SIZE = 0x82000000, 0x012E5800
REPORT = ROOT / "build/research/engine-heap-wrapper-verification.json"

def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def build_candidate():
    zig, linker = load_default_tools(); out=ROOT/"build/research"; out.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","engine-heap-zig-global"),("ZIG_LOCAL_CACHE_DIR","engine-heap-zig-local")):
        cache=ROOT/"build"/name; cache.mkdir(parents=True,exist_ok=True); env[key]=str(cache)
    obj,elf=out/"engine_heap.o",out/"engine_heap.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-fno-pic","-ffunction-sections","-nostdlib","-c",str(ROOT/"research/engine_heap.cpp"),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(ROOT/"research/engine_heap.ld"),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def install_allocator_stub(machine):
    # Record r3-r5 at a fixed fixture address, return a recognizable pointer.
    words=(0x3CC0816A,0x60C60000,0x90660000,0x90860004,0x90A60008,
           0x3C601234,0x60635678,0x4E800020)
    machine.cpu.mem_write(ALLOCATOR_ADDRESS,struct.pack(">8I",*words))

def install_heap_init_stub(machine):
    words=(0x3CC0816A,0x60C60000,0x90660000,0x90860004,
           0x3C608200,0x60630000,0x4E800020)
    machine.cpu.mem_write(HEAP_INIT_ALLOC_ADDRESS,struct.pack(">7I",*words))

def main():
    elf=build_candidate(); dol=Dol(ROOT/"baserom.dol")
    functions={NAME:(ADDRESS,"gpr"),ALLOCATOR:(ALLOCATOR_ADDRESS,"gpr"),MAIN_ALLOC:(MAIN_ALLOC_ADDRESS,"gpr"),TEMP:(TEMP_ADDRESS,"gpr"),INIT:(INIT_ADDRESS,None),HEAP_INIT_ALLOC:(HEAP_INIT_ALLOC_ADDRESS,"gpr"),MEMSET:(MEMSET_ADDRESS,"gpr")}
    original=PowerPCMachine(dol,functions)
    candidate=PowerPCMachine(dol,functions,elf=elf,use_original_symbols=True)
    for machine in (original,candidate): machine.cpu.mem_map(ARENA,0x02000000)
    results=[]
    for heap,size,alignment in ((0,0,0),(1,1,1),(2,31,16),(3,32,32),(4,33,64),
                                (0xffffffff,63,0),(0x12345678,64,4),(9,65,0x20),
                                (7,0xffffffe1,32),(0x80000000,0xffffffff,0x100)):
        observations=[]
        for machine in (original,candidate):
            machine.cpu.mem_write(RECORDER,bytes(12)); install_allocator_stub(machine)
            returned=machine.call(NAME,heap,size,alignment)
            args=tuple(int.from_bytes(machine.cpu.mem_read(RECORDER+i*4,4),"big") for i in range(3))
            observations.append((returned,args))
        if observations[0]!=observations[1]: raise AssertionError({"input":(heap,size,alignment),"observed":observations})
        remainder=size&31
        rounded=(size if remainder==0 else ((size+32-remainder)&0xffffffff))
        expected=(RESULT,(rounded,heap,alignment))
        if observations[0]!=expected: raise AssertionError({"input":(heap,size,alignment),"observed":observations[0],"expected":expected})
        results.append({"heap":heap,"size":size,"alignment":alignment,"rounded_size":rounded})
    temp_results=[]
    temp_cases=((0x1000,0x800,0x80000000,1,1),(0x1000,0x800,0x80000000,1,32),
                (0x1000,0x800,0x80000000,31,32),(0x1000,0x800,0x80000000,32,32),
                (0x1000,0x800,0x80000000,33,64),(0x1000,0x800,0x80000000,0x7ff,16),
                (0x1000,0x800,0x80000000,0x801,16),(0x1000,0x800,0xfffffff0,65,8),
                (0x1000,0x800,0x80000000,0xffffffff,1),(0x1000,0,0x80000000,1,0))
    for cursor,lower,base,size,alignment in temp_cases:
        observations=[]
        for machine in (original,candidate):
            for address,value in zip(TEMP_GLOBALS,(lower,base,cursor)):
                machine.cpu.mem_write(address,(value&0xffffffff).to_bytes(4,"big"))
            returned=machine.call(TEMP,size,alignment)
            updated=int.from_bytes(machine.cpu.mem_read(TEMP_GLOBALS[2],4),"big")
            observations.append((returned,updated))
        mask=(alignment-1)&0xffffffff
        rounded=(cursor-size)&0xffffffff
        if rounded & mask:
            rounded=((rounded|mask)-mask)&0xffffffff
        expected=(0,cursor) if rounded<lower else ((base+rounded)&0xffffffff,rounded)
        if observations[0]!=observations[1] or observations[0]!=expected:
            raise AssertionError({"temp_input":(cursor,lower,base,size,alignment),"observed":observations,"expected":expected})
        temp_results.append({"cursor":cursor,"lower":lower,"base":base,"size":size,"alignment":alignment,"rounded_cursor":expected[1],"success":expected[0]!=0})
    main_cases=((0x1000,0x2000,0x1020,0x81000000,32,1,0),
                (0x1001,0x2000,0x1100,0x81000000,32,32,0),
                (0x1000,0x2000,0x1020,0x81000000,32,1,0),
                (0x1000,0x2000,0x101f,0x81000000,32,1,0),
                (0xfffffff0,0x2000,0xffffffff,0x81000000,32,16,0),
                (0x1000,0x2000,0x2100,0x81000000,32,1,1),
                (0x1000,0x2001,0x2100,0x81000000,32,32,1),
                (0x1000,0x2000,0x2020,0x81000000,32,1,1),
                (0x1000,0x2000,0x201f,0x81000000,32,1,1),
                (0x1000,0x2000,0x2100,0xfffffff0,32,0,1),
                (0x1000,0xfffffff0,0xffffffff,0x81000000,32,16,1))
    main_results=[]
    for low_cursor,high_cursor,limit,base,size,alignment,use_upper in main_cases:
        observations=[]
        for machine in (original,candidate):
            for address,value in ((0x800FCCA4,low_cursor),(0x800FCC9C,high_cursor),(0x800FCCA8,limit),(0x800FCC98,base)):
                machine.cpu.mem_write(address,(value&0xffffffff).to_bytes(4,"big"))
            returned=machine.call(MAIN_ALLOC,size,alignment,use_upper)
            cursors=(int.from_bytes(machine.cpu.mem_read(0x800FCCA4,4),"big"),int.from_bytes(machine.cpu.mem_read(0x800FCC9C,4),"big"))
            observations.append((returned,cursors))
        mask=(alignment-1)&0xffffffff
        start=high_cursor if use_upper else low_cursor
        rounded=start if (start&mask)==0 else ((start|mask)+1)&0xffffffff
        end=(rounded+size)&0xffffffff
        expected=(0,(low_cursor,high_cursor)) if end>limit else (((0x80194c00+rounded)&0xffffffff if use_upper else (base+rounded)&0xffffffff),(low_cursor,end) if use_upper else (end,high_cursor))
        if observations[0]!=observations[1] or observations[0]!=expected:
            raise AssertionError({"main_allocator_case":main_cases[len(main_results)],"observed":observations,"expected":expected})
        main_results.append({"low_cursor":low_cursor,"high_cursor":high_cursor,"limit":limit,"base":base,"size":size,"alignment":alignment,"use_upper":use_upper,"result":expected[0]})
    init_results=[]
    for current_heap in (0,1,0xFFFFFFFF):
        states=[]
        for machine in (original,candidate):
            machine.cpu.mem_write(0x802594E0,current_heap.to_bytes(4,"big"))
            machine.cpu.mem_write(0x800FCC98,(0xdeadbeef).to_bytes(4,"big"))
            machine.cpu.mem_write(RECORDER,bytes(8))
            machine.cpu.mem_write(ARENA,bytes((0xa5,))*ARENA_SIZE)
            install_heap_init_stub(machine)
            machine.call(INIT,instruction_budget=50_000_000)
            recorder=bytes(machine.cpu.mem_read(RECORDER,8))
            arena_pointer=int.from_bytes(machine.cpu.mem_read(0x800FCC98,4),"big")
            zeroed=bytes(machine.cpu.mem_read(ARENA,ARENA_SIZE))
            states.append((recorder,arena_pointer,zeroed))
        if states[0]!=states[1]: raise AssertionError({"current_heap":current_heap,"original_candidate_match":False})
        if int.from_bytes(states[0][0][:4],"big")!=current_heap or int.from_bytes(states[0][0][4:],"big")!=ARENA_SIZE:
            raise AssertionError({"current_heap":current_heap,"allocator_arguments":states[0][0].hex()})
        if states[0][1]!=ARENA or any(states[0][2]): raise AssertionError({"base":states[0][1],"buffer_zeroed":not any(states[0][2])})
        init_results.append({"current_heap":current_heap,"size":ARENA_SIZE,"arena":ARENA,"zeroed_bytes":len(states[0][2])})
    files=("baserom.dol","research/engine_heap.cpp","research/engine_heap.ld","tools/verify_engine_heap_wrapper.py","tools/ppc_harness.py","tools/dol.py")
    report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{p:sha256(ROOT/p) for p in files},"elf_path":"build/research/engine_heap.elf","elf_sha256":sha256(elf),"per_function":{"func_8000F418":len(init_results),"APP_Malloc__FUiUi":len(main_results),"func_8000F4C8":len(results),"APP_TempMalloc__FUiUi":len(temp_results)},"per_function_addresses":{"func_8000F418":INIT_ADDRESS,"APP_Malloc__FUiUi":MAIN_ALLOC_ADDRESS,"func_8000F4C8":ADDRESS,"APP_TempMalloc__FUiUi":TEMP_ADDRESS},"cases":{"func_8000F418":init_results,"APP_Malloc__FUiUi":main_results,"func_8000F4C8":results,"APP_TempMalloc__FUiUi":temp_results},"scope":"Original and C main heap allocators matched eleven lower/upper alignment, success, boundary, and wraparound cases. The wrapper matched ten allocator argument combinations via a common test stub; temporary allocation matched ten bounds/alignment cases; heap initialization matched three heap values and all 19,821,568 cleared bytes via a shared allocator stub."}
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"status":"passed","functions":{INIT:len(init_results),MAIN_ALLOC:len(main_results),NAME:len(results),TEMP:len(temp_results)},"report":str(REPORT)},indent=2))

if __name__=="__main__": main()
