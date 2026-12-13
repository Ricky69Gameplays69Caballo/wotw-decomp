"""Differentially verify the kitchen special-event render routine."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_14, UC_PPC_REG_FPR14,
    UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME, ADDRESS = "Render__10CKitchenSE", 0x8006F68C
SCENE, GAME, EVENT, TABLE, NODES = 0x816D0000, 0x816D4000, 0x816D6000, 0x816D8000, 0x816DA000
CLIP, ALPHA = 0x800B8B68, 0x800B1F58
SOURCE = ROOT / "research/kitchen_render_candidate.cpp"
LINKER = ROOT / "research/kitchen_render_candidate.ld"
REPORT = ROOT / "build/research/kitchen-render-verification.json"

def build():
    zig, linker = load_default_tools(); env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "kitchen-render-zig-global"), ("ZIG_LOCAL_CACHE_DIR", "kitchen-render-zig-local")):
        path = ROOT / "build" / name; path.mkdir(parents=True, exist_ok=True); env[key] = str(path)
    obj, elf = ROOT / "build/research/kitchen_render_candidate.o", ROOT / "build/research/kitchen_render_candidate.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
        "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
        "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT/"include"),
        "-c", str(SOURCE), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(LINKER), "--gc-sections", "-u", NAME,
        str(obj), "-o", str(elf)], cwd=ROOT, check=True)
    return elf

def execute(dol, elf, candidate, seed, phase, tick):
    machine = PowerPCMachine(dol, {NAME:(ADDRESS,"gpr")}, elf=elf if candidate else None); c=machine.cpu
    rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK); c.reg_write(UC_PPC_REG_2,0x802713A0); c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP); c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32)); c.reg_write(UC_PPC_REG_FPSCR,0); c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.mem_write(SCENE,bytes(rng.randbytes(0x300)))
    c.mem_write(GAME,bytes(rng.randbytes(0x400)))
    c.mem_write(TABLE,bytes(rng.randbytes(0x1000)))
    c.mem_write(NODES,bytes(rng.randbytes(0x800)))
    c.mem_write(0x801A5B44,struct.pack(">I",GAME))
    c.mem_write(GAME+0x1e0,struct.pack(">I",SCENE)); c.mem_write(GAME+0x1e8,struct.pack(">I",TABLE))
    event=bytearray(rng.randbytes(0x40)); event[8]=phase; event[9]=tick
    for o in (0x10,0x11,0x12,0x16,0x17,0x18): event[o]=rng.randrange(16)
    for o in (0x1c,0x20): struct.pack_into(">I",event,o,0x816DC000+rng.randrange(0x100)*4)
    c.mem_write(EVENT,bytes(event))
    for i in range(16):
        rec=TABLE+i*0x9c
        node=NODES+i*0x80
        c.mem_write(rec,struct.pack(">I",node))
        c.mem_write(node+0x2c,struct.pack(">f",rng.uniform(0.05,8.0)))
    calls=[]
    def hook(uc,address,size,user):
        if address==CLIP: calls.append(("clip",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4)))
        else: calls.append(("alpha",uc.reg_read(UC_PPC_REG_3),uc.reg_read(UC_PPC_REG_4),uc.reg_read(UC_PPC_REG_5)))
        uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
    c.hook_add(UC_HOOK_CODE,hook,begin=CLIP,end=CLIP)
    c.hook_add(UC_HOOK_CODE,hook,begin=ALPHA,end=ALPHA)
    c.reg_write(UC_PPC_REG_3,EVENT)
    c.emu_start(machine.symbols[NAME] if candidate else ADDRESS,STOP,count=50000)
    return (bytes(c.mem_read(EVENT,0x40)),bytes(c.mem_read(TABLE,0x1000)),calls,
        c.reg_read(UC_PPC_REG_1),c.reg_read(UC_PPC_REG_2),c.reg_read(UC_PPC_REG_13),c.reg_read(UC_PPC_REG_LR),
        tuple(c.reg_read(UC_PPC_REG_14+i) for i in range(18)),tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)),
        c.reg_read(UC_PPC_REG_CR)&0x00FFF000)

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol"); elf=build()
    cases=[(phase,tick) for phase in range(6) for tick in range(256)]
    for n,(phase,tick) in enumerate(cases):
        a=execute(dol,elf,False,0x6F680000+n,phase,tick); b=execute(dol,elf,True,0x6F680000+n,phase,tick)
        if a!=b: raise AssertionError({"case":n,"phase":phase,"tick":tick,"equal_parts":[a[i]==b[i] for i in range(len(a))],"floats":[(o,struct.unpack(">f",a[1][o:o+4])[0],struct.unpack(">f",b[1][o:o+4])[0]) for o in range(0,len(a[1])-3,4) if a[1][o:o+4]!=b[1][o:o+4]],"table_diffs":[(i,a[1][i],b[1][i]) for i in range(len(a[1])) if a[1][i]!=b[1][i]][:24],"calls_a":a[2],"calls_b":b[2]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",
        ROOT/"tools/build_original.py",ROOT/"tools/build_full_game_inventory.py",ROOT/"baserom.dol"]
    rep={"status":"passed","name":NAME,"address":ADDRESS,"size":984,"dol_sha1":dol.sha1,"cases":len(cases),
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:ADDRESS},
        "dependencies":["PSR_ClipAndAddObjectToRenderList@0x800B8B68 and PSR_SetObjectAlpha@0x800B1F58 are intercepted identically; call order/arguments compared"],
        "scope":"Exhausts all byte values for event phase and phase counter (six phases x 256 ticks). Compares event/table memory, every renderer call argument and order, stack/SDA/LR, saved GPR/FPR and preserved CR. Renderer helper internals are outside this routine-level claim.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_render_candidate.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(rep,indent=2)+"\n"); print(f"PASS: {len(cases)} pristine-DOL differential cases")

if __name__=="__main__": main()
