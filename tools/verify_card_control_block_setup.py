"""Compare the recovered CARD control-block global setup with the DOL."""
import hashlib, json, os, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_8009E374", 0x8009E374
GETTER, GETTER_ADDRESS = "func_8009E4C8", 0x8009E4C8
ACQUIRE, ACQUIRE_ADDRESS = "__CARDGetControlBlock", 0x8009E3AC
RELEASE, RELEASE_ADDRESS = "__CARDPutControlBlock", 0x8009E464
FREE, FREE_ADDRESS = "CARDFreeBlocks", 0x8009E4F8
GLOBALS = (0x801EFA5C, 0x801EFB6C)
REPORT = ROOT / "build/research/card-control-block-setup-verification.json"

def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"; out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "card-runtime-zig-global"), ("ZIG_LOCAL_CACHE_DIR", "card-runtime-zig-local")):
        cache = ROOT / "build" / name; cache.mkdir(parents=True, exist_ok=True); env[key] = str(cache)
    obj, elf = out / "card_runtime.o", out / "card_runtime.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-fno-pic", "-ffunction-sections", "-nostdlib", "-c", str(ROOT / "research/card_runtime.cpp"), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/card_runtime.ld"), "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def main():
    elf = build_candidate(); dol = Dol(ROOT / "baserom.dol")
    functions = {NAME:(ADDRESS,"gpr"), GETTER:(GETTER_ADDRESS,"gpr"), ACQUIRE:(ACQUIRE_ADDRESS,"gpr"), RELEASE:(RELEASE_ADDRESS,"gpr"), FREE:(FREE_ADDRESS,"gpr")}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf, use_original_symbols=True)
    cases=[]
    for arg in (0, 0x816A1000, 0x80000000, 0xFFFFFFFF):
        for machine in (original,candidate):
            for address in GLOBALS: machine.cpu.mem_write(address, bytes.fromhex("aabbccdd"))
        for machine in (original,candidate): machine.call(NAME,arg)
        states=[tuple(bytes(m.cpu.mem_read(a,4)) for a in GLOBALS) for m in (original,candidate)]
        if states[0] != states[1]: raise AssertionError({"arg":hex(arg),"states":[[x.hex() for x in y] for y in states]})
        expected=(arg or 0x801EFB70).to_bytes(4,"big")
        if states[0] != (expected,expected): raise AssertionError({"arg":hex(arg),"observed":[x.hex() for x in states[0]]})
        cases.append(hex(arg))
    getter_cases=[]
    for slot in (-2,-1,0,1,2,0x7fffffff):
        for machine in (original,candidate):
            machine.cpu.mem_write(0x801EF950, bytes(0x220))
            machine.cpu.mem_write(0x801EF954, (0x12345678).to_bytes(4,"big"))
            machine.cpu.mem_write(0x801EFA64, (0xFEDCBA98).to_bytes(4,"big"))
        outputs=[machine.call(GETTER,slot) for machine in (original,candidate)]
        if outputs[0] != outputs[1]: raise AssertionError({"slot":slot,"outputs":outputs})
        expected=(-128 if slot < 0 or slot >= 2 else (0x12345678 if slot == 0 else -0x01234568)) & 0xffffffff
        if outputs[0] != expected: raise AssertionError({"slot":slot,"observed":outputs[0],"expected":expected})
        getter_cases.append(slot)
    acquire_cases=[]
    out_ptr=0x816A4000
    for slot, attached, occupied, result_code in (
        (-1,1,1,0), (2,1,1,0), (0,0,1,0), (0,1,0,0),
        (0,1,1,0xffffffff), (0,1,1,0), (1,1,1,7),
    ):
        snapshots=[]; outputs=[]
        for machine in (original,candidate):
            machine.cpu.mem_write(0x801EF950, bytes(0x220))
            machine.cpu.mem_write(out_ptr, bytes.fromhex("cafebabe"))
            if 0 <= slot < 2:
                base=0x801EF950+slot*0x110
                machine.cpu.mem_write(base, occupied.to_bytes(4,"big"))
                machine.cpu.mem_write(base+4, result_code.to_bytes(4,"big"))
                machine.cpu.mem_write(base+0xd0, (0x11223344).to_bytes(4,"big"))
                machine.cpu.mem_write(base+0x10c, attached.to_bytes(4,"big"))
            outputs.append(machine.call(ACQUIRE,slot,out_ptr))
            snapshots.append((bytes(machine.cpu.mem_read(0x801EF950,0x220)),bytes(machine.cpu.mem_read(out_ptr,4))))
        if outputs[0] != outputs[1] or snapshots[0] != snapshots[1]:
            raise AssertionError({"slot":slot,"outputs":outputs,"snapshots":[[x.hex() for x in state] for state in snapshots]})
        acquire_cases.append({"slot":slot,"attached":attached,"occupied":occupied,"result":result_code})
    release_cases=[]
    block_ptr=0x816A5000
    for occupied, old_result, new_result in ((0,0,5),(0,0xffffffff,6),(1,0,7),(1,0xffffffff,8),(0,0xffffffff,0xffffffff)):
        outputs=[]; states=[]
        for machine in (original,candidate):
            machine.cpu.mem_write(block_ptr, bytes(0x110))
            machine.cpu.mem_write(block_ptr,occupied.to_bytes(4,"big"))
            machine.cpu.mem_write(block_ptr+4,old_result.to_bytes(4,"big"))
            outputs.append(machine.call(RELEASE,block_ptr,new_result))
            states.append(bytes(machine.cpu.mem_read(block_ptr,0x110)))
        if outputs[0] != outputs[1] or states[0] != states[1]:
            raise AssertionError({"release_case":(occupied,old_result,new_result),"outputs":outputs})
        release_cases.append({"occupied":occupied,"old_result":old_result,"new_result":new_result})
    free_cases=[]
    meta_ptr, dir_ptr = 0x816A7000, 0x816A8000
    out_bytes, out_files = 0x816AA000, 0x816AA004
    for slot, attached, occupied, status, has_cache, pattern, use_byte_out, use_file_out in (
        (-1,1,1,0,1,"all",1,1), (2,1,1,0,1,"all",1,1),
        (0,0,1,0,1,"all",1,1), (0,1,0,0,1,"all",1,1),
        (0,1,1,0xffffffff,1,"all",1,1), (0,1,1,0,0,"all",1,1),
        (0,1,1,0,1,"none",1,1), (0,1,1,0,1,"edges",1,1),
        (1,1,1,0,1,"alternate",0,1), (0,1,1,0,1,"all",1,0),
        (0,1,1,0,1,"edges",0,0),
    ):
        free_states=[]; free_outputs=[]
        for machine in (original,candidate):
            machine.cpu.mem_write(0x801EF950,bytes(0x220))
            machine.cpu.mem_write(out_bytes,bytes.fromhex("cafebabe"))
            machine.cpu.mem_write(out_files,bytes.fromhex("deadbeef"))
            machine.cpu.mem_write(meta_ptr,bytes(0x20)); machine.cpu.mem_write(meta_ptr+6,(32).to_bytes(2,"big"))
            machine.cpu.mem_write(dir_ptr,bytes(127*0x40))
            for i in range(127):
                free = pattern == "all" or (pattern == "edges" and i in (0,126)) or (pattern == "alternate" and i%2==0)
                machine.cpu.mem_write(dir_ptr+i*0x40+8,bytes((0xff if free else 0,)))
            if 0 <= slot < 2:
                base=0x801EF950+slot*0x110
                machine.cpu.mem_write(base,occupied.to_bytes(4,"big")); machine.cpu.mem_write(base+4,status.to_bytes(4,"big"))
                machine.cpu.mem_write(base+0xc,(9).to_bytes(4,"big")); machine.cpu.mem_write(base+0xd0,(0x11223344).to_bytes(4,"big"))
                machine.cpu.mem_write(base+0x10c,attached.to_bytes(4,"big"))
                machine.cpu.mem_write(base+0x84,(dir_ptr if has_cache else 0).to_bytes(4,"big"))
                machine.cpu.mem_write(base+0x88,(meta_ptr if has_cache else 0).to_bytes(4,"big"))
            free_outputs.append(machine.call(FREE,slot,out_bytes if use_byte_out else 0,out_files if use_file_out else 0))
            free_states.append((bytes(machine.cpu.mem_read(0x801EF950,0x220)),bytes(machine.cpu.mem_read(out_bytes,4)),bytes(machine.cpu.mem_read(out_files,4))))
        if free_outputs[0] != free_outputs[1] or free_states[0] != free_states[1]:
            raise AssertionError({"free_case":(slot,attached,occupied,status,has_cache,pattern,use_byte_out,use_file_out),"outputs":free_outputs})
        if slot < 0 or slot >= 2 or not attached:
            expected_result=-128; expected_bytes=0xcafebabe; expected_files=0xdeadbeef
        elif not occupied:
            expected_result=-3; expected_bytes=0xcafebabe; expected_files=0xdeadbeef
        elif status == 0xffffffff:
            expected_result=-1; expected_bytes=0xcafebabe; expected_files=0xdeadbeef
        elif not has_cache:
            expected_result=-6; expected_bytes=0xcafebabe; expected_files=0xdeadbeef
        else:
            expected_result=0; expected_bytes=288
            expected_files={"all":127,"none":0,"edges":2,"alternate":64}[pattern]
        expected_result &= 0xffffffff
        if free_outputs[0] != expected_result:
            raise AssertionError({"free_case":(slot,attached,occupied,status,has_cache,pattern),"observed":free_outputs[0],"expected":expected_result})
        got_bytes=int.from_bytes(free_states[0][1],"big"); got_files=int.from_bytes(free_states[0][2],"big")
        if use_byte_out and got_bytes != expected_bytes:
            raise AssertionError({"free_bytes":got_bytes,"expected":expected_bytes,"pattern":pattern})
        if use_file_out and got_files != expected_files:
            raise AssertionError({"unused_entries":got_files,"expected":expected_files,"pattern":pattern})
        free_cases.append({"slot":slot,"attached":attached,"occupied":occupied,"status":status,"cache":has_cache,"pattern":pattern,"bytes_out":use_byte_out,"files_out":use_file_out})
    sources=["baserom.dol","research/card_runtime.cpp","research/card_runtime.ld","tools/verify_card_control_block_setup.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"source_sha256":{p:sha256(ROOT/p) for p in sources},"elf_path":"build/research/card_runtime.elf","elf_sha256":sha256(elf),"per_function":{"func_8009E374":len(cases),"func_8009E4C8":len(getter_cases),"__CARDGetControlBlock":len(acquire_cases),"__CARDPutControlBlock":len(release_cases),"CARDFreeBlocks":len(free_cases)},"per_function_addresses":{"func_8009E374":ADDRESS,"func_8009E4C8":GETTER_ADDRESS,"__CARDGetControlBlock":ACQUIRE_ADDRESS,"__CARDPutControlBlock":RELEASE_ADDRESS,"CARDFreeBlocks":FREE_ADDRESS},"cases":{"func_8009E374":cases,"func_8009E4C8":getter_cases,"__CARDGetControlBlock":acquire_cases,"__CARDPutControlBlock":release_cases,"CARDFreeBlocks":free_cases},"scope":"Original DOL and C reconstructions agree on control-block setup, status lookup, acquire/release, and CARDFreeBlocks outputs, slot/error paths, cache-missing paths, unused-entry counts, and null optional outputs. OS interrupt routines remain the original DOL routines."}
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"status":"passed","functions":{NAME:len(cases),GETTER:len(getter_cases),ACQUIRE:len(acquire_cases),RELEASE:len(release_cases),FREE:len(free_cases)},"report":str(REPORT)},indent=2))

if __name__ == "__main__": main()
