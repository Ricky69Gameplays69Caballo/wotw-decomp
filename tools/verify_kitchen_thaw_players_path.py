"""Compare the Kitchen Process thaw-player block with the pristine DOL."""
import hashlib, json, os, random, struct, subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_2, UC_PPC_REG_3,
    UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_13, UC_PPC_REG_14, UC_PPC_REG_FPR14,
    UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_31)

NAME, START, END = "ProcessKitchenUnfreezePlayersPath", 0x8006F260, 0x8006F2DC
UNFREEZE, GAME, EVENT = 0x8003BBE0, 0x816D4000, 0x816D0000
SOURCE=ROOT/"research/kitchen_thaw_players_path.cpp"
LINKER=ROOT/"research/kitchen_thaw_players_path.ld"
REPORT=ROOT/"build/research/kitchen-thaw-players-path-verification.json"

def build():
    zig, linker=load_default_tools(); env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","kitchen-thaw-zig-global"),("ZIG_LOCAL_CACHE_DIR","kitchen-thaw-zig-local")):
        path=ROOT/"build"/name; path.mkdir(parents=True,exist_ok=True); env[key]=str(path)
    obj,elf=ROOT/"build/research/kitchen_thaw_players_path.o",ROOT/"build/research/kitchen_thaw_players_path.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding",
        "-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize",
        "-fno-slp-vectorize","-fno-pic","-nostdlib","-I",str(ROOT),"-I",str(ROOT/"include"),
        "-c",str(SOURCE),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(linker),"-m","elf32ppc","-T",str(LINKER),"--gc-sections","-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def execute(dol,elf,candidate,seed,state,count,active_mask):
    machine=PowerPCMachine(dol,{NAME:(START,"gpr")},elf=elf if candidate else None); c=machine.cpu; rng=random.Random(seed)
    for i in range(32): c.reg_write(UC_PPC_REG_0+i,rng.getrandbits(32))
    for i in range(18): c.reg_write(UC_PPC_REG_FPR14+i,rng.getrandbits(64))
    c.reg_write(UC_PPC_REG_1,STACK);c.reg_write(UC_PPC_REG_2,0x802713A0);c.reg_write(UC_PPC_REG_13,0x802613A0)
    c.reg_write(UC_PPC_REG_LR,STOP);c.reg_write(UC_PPC_REG_CR,rng.getrandbits(32));c.reg_write(UC_PPC_REG_CTR,rng.getrandbits(32))
    c.reg_write(UC_PPC_REG_XER,rng.getrandbits(32));c.reg_write(UC_PPC_REG_FPSCR,0);c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.reg_write(UC_PPC_REG_0+23,0x801A0000)
    game=bytearray(rng.randbytes(0x70000))
    c.mem_write(GAME,bytes(game))
    c.mem_write(EVENT,bytes(rng.randbytes(0x20)));c.mem_write(EVENT+8,struct.pack(">I",state))
    for i in range(count):
        c.mem_write(GAME+i*0xB400+0xB8A8,struct.pack(">I",1 if (active_mask>>i)&1 else 0))
    c.mem_write(GAME+0x2D874,bytes([count]))
    c.mem_write(0x801A5B44,struct.pack(">I",GAME))
    calls=[]
    def hook(uc,address,size,user):
        if address==UNFREEZE:
            calls.append(uc.reg_read(UC_PPC_REG_3));uc.reg_write(UC_PPC_REG_PC,uc.reg_read(UC_PPC_REG_LR))
        elif address==END:
            uc.reg_write(UC_PPC_REG_PC,STOP)
    c.hook_add(UC_HOOK_CODE,hook,begin=UNFREEZE,end=UNFREEZE)
    if not candidate:c.hook_add(UC_HOOK_CODE,hook,begin=END,end=END)
    if candidate:c.reg_write(UC_PPC_REG_31,EVENT)
    else:c.reg_write(UC_PPC_REG_31,EVENT)
    if candidate:c.reg_write(UC_PPC_REG_3,EVENT)
    c.emu_start(machine.symbols[NAME] if candidate else START,STOP,count=50000)
    return (calls,bytes(c.mem_read(EVENT,0x20)),bytes(c.mem_read(GAME,0x70000)),
        tuple(c.reg_read(UC_PPC_REG_FPR14+i) for i in range(18)))

def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True);REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/"baserom.dol");elf=build();cases=[]
    states=[0,0x03190000,0x031A0000,0x031A0001,0x031AFFFF,0x031B0000,0xFFFF0000]
    for state in states:
        for count in range(0,9):
            masks={0,(1<<count)-1} if count else {0}
            if count>2:masks.add(sum(1<<i for i in range(count) if i%2==0))
            for mask in sorted(masks):cases.append((state,count,mask))
    for n,(state,count,mask) in enumerate(cases):
        try:a=execute(dol,elf,False,0x6F260000+n,state,count,mask);b=execute(dol,elf,True,0x6F260000+n,state,count,mask)
        except Exception as error:raise RuntimeError({"case":n,"state":hex(state),"count":count,"active_mask":hex(mask)}) from error
        if a!=b:raise AssertionError({"case":n,"state":hex(state),"count":count,"active_mask":hex(mask),"equal_parts":[a[i]==b[i] for i in range(len(a))],"calls_original":a[0],"calls_candidate":b[0]})
    tracked=[SOURCE,LINKER,Path(__file__),ROOT/"tools/ppc_harness.py",ROOT/"tools/dol.py",ROOT/"baserom.dol"]
    report={"status":"passed","name":NAME,"address":START,"end_address":END,"cases":len(cases),"dol_sha1":dol.sha1,
        "calls_compared":{NAME:len(cases)},"per_function_addresses":{NAME:START},"dependencies":["UnFreezePlayer__11CPlayerAnim@0x8003BBE0 intercepted identically; player animation arguments and order compared"],
        "scope":"Covers state high-word gates 0x031A and neighboring values, player counts 0-8, empty/full/alternating active flags, and exact UnFreezePlayer argument/order. Compares event and game-global fixture memory and preserved FPRs. The DOL side stops at the path continuation, so enclosing-function ABI/register behavior is outside scope. This is not verification of the enclosing Process__10CKitchenSE function.",
        "source_sha256":{str(p.relative_to(ROOT)).replace("\\","/"):hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path":"build/research/kitchen_thaw_players_path.elf","elf_sha256":hashlib.sha256(elf.read_bytes()).hexdigest()}
    REPORT.write_text(json.dumps(report,indent=2)+"\n");print(f"PASS: {len(cases)} pristine-DOL thaw-path comparisons")

if __name__=="__main__":main()
