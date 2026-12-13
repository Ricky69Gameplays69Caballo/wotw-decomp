"""Differentially test EXI device-query orchestration against the original DOL."""
import hashlib, json, os, subprocess
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STACK, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
    UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME, ADDRESS = "func_80090524", 0x80090524
ADDR = {"OSDisableInterrupts": 0x8008B060, "OSRestoreInterrupts": 0x8008B088,
        "__OSMaskInterrupts": 0x8008B428, "__OSUnmaskInterrupts": 0x8008B4B0,
        "func_8008F6E4": 0x8008F6E4, "func_8008F620": 0x8008F620,
        "func_80090314": 0x80090314, "EXISelect": 0x8008FB54,
        "func_8008EFEC": 0x8008EFEC, "func_8008F3D4": 0x8008F3D4,
        "EXIDeselect": 0x8008FC80, "func_8008EEF8": 0x8008EEF8,
        "func_800C9264": 0x800C9264, "EXIUnlock": 0x80090408,
        "callback": 0x81FFFE00}
TABLE, MMIO, OUT = 0x801EE120, 0xCC006800, 0x801E0000
CASES = [
    # ch, dev, flags, dev-cache, global-cache, ext-id, probes, transfer-start, select, transfers, checks, deselect, owner, qcount
    (0, 2, 0, 0, 0, 0x12340000, [], 1, 1, [1,1], [1,1], 1, 0, 0),
    (0, 0, 0, 0, 0, 0, [0], 1, 1, [1,1], [1,1], 1, 0, 0),
    (0, 0, 8, 0x777, 0x777, 0, [1], 1, 1, [1,1], [1,1], 1, 0, 0),
    (0, 0, 0, 1, 0, 0, [1,0], 1, 1, [1,1], [1,1], 1, 0, 0),
    (0, 0, 8, 1, 0, 0, [1], 1, 1, [1,1], [1,1], 1, 0, 0),
    (0, 1, 0, 4, 9, 0, [], 0, 1, [1,1], [1,1], 1, 0, 0),
    (1, 1, 0x10, 3, 8, 0, [], 1, 0, [1,1], [1,1], 1, 0, 0),
    (2, 0, 0x18, 0, 0, 0, [], 1, 1, [0,1], [1,1], 1, 0, 0),
    (3, 2, 0x10, 0, 0, 0, [], 1, 1, [1,1], [1,1], 0, 5, 2),
]

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "90524-global"), ("ZIG_LOCAL_CACHE_DIR", "90524-local")):
        path = ROOT / "build" / folder; path.mkdir(parents=True, exist_ok=True); env[key] = str(path)
    src = ROOT / "research/func_80090524_candidates.cpp"; obj = ROOT / "build/research/func_80090524.o"; elf = ROOT / "build/research/func_80090524.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    defs = [f"--defsym={name}={address:#x}" for name, address in ADDR.items() if name != "callback"]
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_80090524.ld"), "--gc-sections", f"-u{NAME}", *defs, str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def run(dol, elf, candidate, case):
    ch, dev_id, flags, dev_cache, global_cache, ext_id, probes, start_ok, select_ok, transfers, checks, deselect_ok, owner, qcount = case
    m = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf if candidate else None, use_original_symbols=candidate); c=m.cpu
    c.mem_map(0xCC000000, 0x10000); c.mem_write(TABLE, bytes(8*0x40)); c.mem_write(OUT, (0xCCCCCCCC).to_bytes(4,"big"))
    d=TABLE+ch*0x40; c.mem_write(d+0x0C,flags.to_bytes(4,"big")); c.mem_write(d+0x20,dev_cache.to_bytes(4,"big")); c.mem_write(d+0x1C,(0xABCD1234).to_bytes(4,"big")); c.mem_write(d+0x18,owner.to_bytes(4,"big")); c.mem_write(d+0x24,qcount.to_bytes(4,"big")); c.mem_write(d+0x2C,ADDR["callback"].to_bytes(4,"big"))
    c.mem_write(0x800030C0+ch*4,global_cache.to_bytes(4,"big")); c.mem_write(0x80259A68,ext_id.to_bytes(4,"big"))
    calls=[]; probe_i=0; transfer_i=0; check_i=0
    def hook(uc,pc,size,user):
        nonlocal probe_i,transfer_i,check_i
        if pc == ADDR["OSDisableInterrupts"]:
            calls.append(("disable",)); uc.reg_write(UC_PPC_REG_3,0x55); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc == ADDR["OSRestoreInterrupts"]:
            calls.append(("restore",uc.reg_read(UC_PPC_REG_3))); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc in (ADDR["__OSMaskInterrupts"],ADDR["__OSUnmaskInterrupts"]):
            calls.append(("mask" if pc==ADDR["__OSMaskInterrupts"] else "unmask",uc.reg_read(UC_PPC_REG_3))); uc.reg_write(UC_PPC_REG_3,0); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc == ADDR["func_8008F6E4"]:
            v=probes[min(probe_i,len(probes)-1)] if probes else 1; probe_i+=1; calls.append(("probe",uc.reg_read(UC_PPC_REG_3),v)); uc.reg_write(UC_PPC_REG_3,v); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc == ADDR["func_8008F620"]:
            args=tuple(uc.reg_read(UC_PPC_REG_3+i) for i in range(4)); calls.append(("set-reg",)+args); reg=MMIO+args[0]*0x14; old=int.from_bytes(uc.mem_read(reg,4),"big"); val=old&0x7f5
            if args[1]:val|=2
            if args[2]:val|=8
            if args[3]:val|=0x800
            uc.mem_write(reg,val.to_bytes(4,"big")); uc.reg_write(UC_PPC_REG_3,old); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc == ADDR["func_80090314"]:
            a,b,p=(uc.reg_read(UC_PPC_REG_3+i) for i in range(3)); calls.append(("ready",a,b,"callback" if p else None)); uc.reg_write(UC_PPC_REG_3,start_ok); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc == ADDR["EXISelect"]:
            calls.append(("select",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),uc.reg_read(UC_PPC_REG_5))); uc.reg_write(UC_PPC_REG_3,select_ok); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc == ADDR["func_8008EFEC"]:
            a,p,n,x,y=(uc.reg_read(UC_PPC_REG_3+i) for i in range(5)); v=transfers[min(transfer_i,len(transfers)-1)]; transfer_i+=1; calls.append(("transfer",a,"stack" if STACK-0x1000<=p<STACK else p,n,x,y,v))
            if p and v: uc.mem_write(p,(0x12345678).to_bytes(4,"big"))
            uc.reg_write(UC_PPC_REG_3,v); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc == ADDR["func_8008F3D4"]:
            v=checks[min(check_i,len(checks)-1)]; check_i+=1; calls.append(("check",uc.reg_read(UC_PPC_REG_3),v)); uc.reg_write(UC_PPC_REG_3,v); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc == ADDR["EXIDeselect"]:
            calls.append(("deselect",uc.reg_read(UC_PPC_REG_3))); uc.reg_write(UC_PPC_REG_3,deselect_ok); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc == ADDR["func_8008EEF8"]:
            calls.append(("irq-policy",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4))); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc == ADDR["func_800C9264"]:
            dst,src,n=(uc.reg_read(UC_PPC_REG_3+i) for i in range(3)); calls.append(("queue-copy",dst,src,n)); uc.mem_write(dst,bytes(uc.mem_read(src,n))); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif pc == ADDR["callback"]:
            calls.append(("callback",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4))); uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,hook)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,0)
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_MSR,0x2000); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_3,ch); c.reg_write(UC_PPC_REG_3+1,dev_id); c.reg_write(UC_PPC_REG_3+2,OUT)
    c.emu_start(m.symbols[NAME],STOP,count=100000)
    return c.reg_read(UC_PPC_REG_3),calls,bytes(c.mem_read(d,0x40)),bytes(c.mem_read(OUT,4)),bytes(c.mem_read(MMIO,0x40)),bytes(c.mem_read(0x800030C0,0x10)),c.reg_read(UC_PPC_REG_1)

def main():
    elf,dol=build(),Dol(ROOT/"baserom.dol")
    for case in CASES:
        a=run(dol,elf,False,case); b=run(dol,elf,True,case)
        if a!=b: raise SystemExit(f"input={case}: DOL and candidate differ\nDOL={a}\nC={b}")
    tracked=["research/func_80090524_candidates.cpp","research/func_80090524.ld","tools/verify_func_80090524.py","tools/ppc_harness.py","tools/dol.py"]
    report={"status":"passed","dol_sha1":dol.sha1,"suite":NAME,"cases":len(CASES),"calls_compared":{NAME:len(CASES)},"per_function_addresses":{NAME:ADDRESS},"comparison":"return, external-call ordering and arguments, output, channel state, MMIO register, cache, queue and stack matched for nine early-exit and transfer scenarios; hardware/runtime helpers were deterministic test doubles","source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in tracked},"elf_path":"build/research/func_80090524.elf","elf_sha256":hashlib.sha256((ROOT/"build/research/func_80090524.elf").read_bytes()).hexdigest()}
    (ROOT/"build/research/func-80090524-verification.json").write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(CASES)} DOL comparisons for {NAME}")

if __name__=="__main__":main()
