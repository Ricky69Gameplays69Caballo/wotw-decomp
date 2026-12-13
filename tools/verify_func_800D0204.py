"""Differentially verify the animation-channel dispatcher against the pristine DOL."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3,
    UC_PPC_REG_13, UC_PPC_REG_14, UC_PPC_REG_FPR1, UC_PPC_REG_FPR14, UC_PPC_REG_LR, UC_PPC_REG_CR,
    UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME, ADDRESS = "func_800D0204", 0x800D0204
CONTEXT, OBJECT, NODES, TABLE = 0x816D8000, 0x816D9000, 0x816DA000, 0x816DB000
SOURCE = ROOT / "research/func_800D0204_candidates.cpp"
LINKER = ROOT / "research/func_800D0204.ld"
REPORT = ROOT / "build/research/func-800D0204-verification.json"

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "d0204-zig-global"), ("ZIG_LOCAL_CACHE_DIR", "d0204-zig-local")):
        path = ROOT / "build" / dirname; path.mkdir(parents=True, exist_ok=True); env[key] = str(path)
    obj, elf = ROOT / "build/research/func_800D0204.o", ROOT / "build/research/func_800D0204.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(SOURCE), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER), "--gc-sections", "-u", NAME,
        str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def fixture(seed, kinds):
    rng = random.Random(seed)
    ctx = bytearray(rng.randbytes(0x40)); obj = bytearray(rng.randbytes(0x300))
    nodes = [bytearray(rng.randbytes(0x40)) for _ in kinds]
    struct.pack_into(">I", ctx, 8, OBJECT); struct.pack_into(">f", ctx, 0x0C, 0.75)
    struct.pack_into(">I", obj, 0x18, 0)
    struct.pack_into(">I", ctx, 0x10, NODES if nodes else 0)
    table = b"".join(struct.pack(">f", v) for v in (0.0, 0.25, 0.5, 0.75, 1.0, -0.5, 1.25, 2.0))
    for i, node in enumerate(nodes):
        struct.pack_into(">II", node, 0, NODES+(i+1)*0x40 if i+1<len(nodes) else 0, kinds[i])
        struct.pack_into(">fff", node, 8, 0.4, -0.7, 0.5)
        struct.pack_into(">I", node, 0x18, 1 if kinds[i] in (1,17) else 0)
        struct.pack_into(">I", node, 0x28, 0x00018000 + (i<<12))
        struct.pack_into(">f", node, 0x24, 0.35 + i*0.1)
        # D06B0 consumes the channel nested at node+8 for kinds 7, 14, 15, 16.
        if kinds[i] in (7,14,15,16):
            struct.pack_into(">II", node, 8, TABLE, 8)
            struct.pack_into(">fff", node, 0x10, 0.25, 2.0, 0.2)
            struct.pack_into(">I", node, 0x1C, 1)
            struct.pack_into(">fff", node, 0x20, 0.4, 0.6, 0.0)
        if kinds[i] in (6,11,12,13):
            struct.pack_into(">iii", node, 8, -2, 3, 1)
        if kinds[i] == 1:
            struct.pack_into(">ff", node, 8, 1.2, -2.4)
        if kinds[i] == 17:
            struct.pack_into(">III", node, 8, 1, 0, 1)
    return bytes(ctx), bytes(obj), b"".join(nodes), table

def execute(dol, elf, candidate, seed, kinds, mode):
    machine=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},elf=elf if candidate else None); c=machine.cpu
    rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0)
    c.reg_write(UC_PPC_REG_13,0x802613A0); c.reg_write(UC_PPC_REG_LR,STOP)
    c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    ctx,obj,nodes,table=fixture(seed,kinds)
    c.mem_write(CONTEXT,ctx); c.mem_write(OBJECT,obj); c.mem_write(NODES,nodes or bytes(0x40)); c.mem_write(TABLE,table)
    c.mem_write(0x80259EA0,struct.pack(">I",mode)); c.mem_write(0x80259EA8,bytes(4))
    c.mem_write(0x80243580,bytes(0x60))
    # Intercept the renderer/event service boundary and compare its full argument
    # state. Animation and conversion helpers still execute from the pristine DOL.
    calls=[]
    def service(uc,address,size,user):
        calls.append((address,tuple(uc.reg_read(UC_PPC_REG_3+i) for i in range(8)),
                      uc.reg_read(UC_PPC_REG_FPR1)))
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    for address in (0x800CCA64,0x800CCEEC,0x800CCC34):
        c.hook_add(UC_HOOK_CODE,service,begin=address,end=address)
    c.reg_write(UC_PPC_REG_3,CONTEXT)
    try:
        c.emu_start(machine.symbols[NAME] if candidate else ADDRESS,STOP,count=500000)
    except Exception as error:
        raise RuntimeError(f"execution failed at PC={c.reg_read(UC_PPC_REG_PC):#x}, candidate={candidate}") from error
    saved_gprs=tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18))
    saved_fprs=tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18))
    return (bytes(c.mem_read(CONTEXT,0x40)),bytes(c.mem_read(OBJECT,0x300)),
        bytes(c.mem_read(NODES,max(0x40,len(nodes)))),bytes(c.mem_read(0x80259EA0,0x10)),
        bytes(c.mem_read(0x80243580,0x60)),calls,
        c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_2),c.reg_read(UC_PPC_REG_13),c.reg_read(UC_PPC_REG_LR),
        saved_gprs,saved_fprs,c.reg_read(UC_PPC_REG_CR)&0x00FFF000)

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol"); elf=build()
    cases=[([kind],mode) for kind in range(18) for mode in (0,3)]
    cases += [([1,2,3,5,7,8,11,14,17],3),([17,16,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1],0),([99,0,18],0)]
    for n,(kinds,mode) in enumerate(cases):
        expected=execute(dol,elf,False,0xD0204000+n,kinds,mode)
        actual=execute(dol,elf,True,0xD0204000+n,kinds,mode)
        if expected!=actual:
            raise AssertionError({"case":n,"kinds":kinds,"mode":mode,"context_equal":expected[0]==actual[0],
                "object_equal":expected[1]==actual[1],"nodes_equal":expected[2]==actual[2],
                "globals_equal":expected[3]==actual[3],"channel_output_equal":expected[4]==actual[4],
                "calls_equal":expected[5]==actual[5],"calls_expected":expected[5],"calls_actual":actual[5],
                "abi_equal":expected[6:]==actual[6:]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    rep={"status":"passed","name":NAME,"address":ADDRESS,"size":744,"dol_sha1":dol.sha1,"cases":len(cases),
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},
        "dependencies":["channel helpers at 0x800D04FC, 0x800D05F8, 0x800D0654, 0x800D06B0, 0x800D0774, 0x800D08F8",
            "renderer setters at 0x800CEB08, 0x800CEB30, 0x800CEB58, 0x800CEB8C, and 0x800CEBF8 run directly from DOL"],
        "scope":"Exercises all 18 channel kinds individually in modes 0 and 3, plus three mixed/unknown-kind linked-list scenarios. Compares complete context, 0x300-byte render object, channel nodes, affected SDA globals, renderer setter arguments, global channel output record, stack/SDA/LR, saved GPR/FPR and preserved CR. Animation-channel, conversion, and final channel setters execute from pristine DOL in both runs.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/func_800D0204.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(rep,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL differential cases")

if __name__=="__main__": main()
