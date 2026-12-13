"""Explore the m2c-derived quick-game state handler against the retail DOL."""
import os,struct,subprocess,json,itertools,hashlib
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5,UC_PPC_REG_LR,UC_PPC_REG_PC
from dol import Dol
from ppc_harness import ROOT,PowerPCMachine,load_default_tools

NAME,ADDRESS="func_80028768",0x80028768
SELF,GAME,STATE,PAD,METHOD,OBJ=0x81600000,0x81610000,0x81620000,0x81630000,0x810F0000,0x81650000
DEP_ARITY={0x8001598C:3,0x80014408:1,0x800066C8:2,0x8001083C:2,0x80011730:2,0x80012240:1,0x800122CC:1,0x80012358:1,0x8001288C:4,0x80012988:4,0x80012AD0:2,0x8007AAAC:2}
DEPS=(0x8001598C,0x80014408,0x800066C8,0x8001083C,0x80011730,0x80012240,
      0x800122CC,0x80012358,0x8001288C,0x80012988,0x80012AD0,0x8007AAAC)

def build():
    zig,ld=load_default_tools();env=os.environ.copy()
    for key,name in (("ZIG_GLOBAL_CACHE_DIR","experiment-28768-global"),("ZIG_LOCAL_CACHE_DIR","experiment-28768-local")):
        p=ROOT/"build"/name;p.mkdir(parents=True,exist_ok=True);env[key]=str(p)
    obj=ROOT/"build/research/f28768.o";elf=ROOT/"build/research/f28768.elf"
    subprocess.run([str(zig),"c++","-target","powerpc-freestanding-none","-O2","-ffreestanding","-fno-exceptions","-fno-rtti","-fno-stack-protector","-ffp-contract=off","-fno-vectorize","-fno-slp-vectorize","-fno-pic","-nostdlib","-c",str(ROOT/"research/func_80028768_candidates.cpp"),"-o",str(obj)],cwd=ROOT,env=env,check=True)
    subprocess.run([str(ld),"-m","elf32ppc","-T",str(ROOT/"research/func_80028768_test.ld"),"-u",NAME,str(obj),"-o",str(elf)],cwd=ROOT,check=True)
    return elf

def run(dol,elf,candidate,state0,state1,tick,responses=None):
    m=PowerPCMachine(dol,{NAME:(ADDRESS,"gpr")},**({"elf":elf} if candidate else {}))
    m.cpu.mem_write(SELF,bytes(0x3700));m.cpu.mem_write(GAME,bytes(0x7000));m.cpu.mem_write(STATE,bytes(0x1000));m.cpu.mem_write(PAD,bytes(0x100));m.cpu.mem_write(OBJ,bytes(0x1000))
    m.cpu.mem_write(SELF+0x1C,METHOD.to_bytes(4,"big"));m.cpu.mem_write(GAME+0x518,STATE.to_bytes(4,"big"));m.cpu.mem_write(GAME+0x4FC,PAD.to_bytes(4,"big"));m.cpu.mem_write(GAME+0x2D894,(PAD+0x80).to_bytes(4,"big"))
    m.cpu.mem_write(SELF+0x2080,state0.to_bytes(4,"big"));m.cpu.mem_write(SELF+0x2084,state1.to_bytes(4,"big"))
    # Vtable entries used by completion callbacks: signed this offsets, then raw PPC code addresses.
    m.cpu.mem_write(METHOD+0x30,b"\0\0");m.cpu.mem_write(METHOD+0x34,METHOD.to_bytes(4,"big"));m.cpu.mem_write(METHOD+0x38,b"\0\0");m.cpu.mem_write(METHOD+0x3C,METHOD.to_bytes(4,"big"));m.cpu.mem_write(METHOD,b"\x4e\x80\x00\x20");m.cpu.mem_write(OBJ+0x24,METHOD.to_bytes(4,"big"));m.cpu.mem_write(SELF+0x1270,OBJ.to_bytes(4,"big"));m.cpu.mem_write(SELF+0x19B0,OBJ.to_bytes(4,"big"))
    m.cpu.mem_write(0x801A5B44,GAME.to_bytes(4,"big"));m.cpu.mem_write(0x801A5BF0,(0).to_bytes(4,"big"))
    for addr in DEPS:m.cpu.mem_write(addr,b"\x4e\x80\x00\x20")
    calls=[];dep_calls=[]
    def hook(cpu,pc,size,data):
        if pc in DEPS:
            dep_calls.append((pc,cpu.reg_read(UC_PPC_REG_LR),cpu.reg_read(UC_PPC_REG_3),cpu.reg_read(UC_PPC_REG_4),cpu.reg_read(UC_PPC_REG_5)))
        if pc==0x8000650C:
            calls.append((cpu.reg_read(UC_PPC_REG_LR),*(cpu.reg_read(r) for r in (UC_PPC_REG_3,UC_PPC_REG_4,UC_PPC_REG_5))))
            button,player=cpu.reg_read(UC_PPC_REG_4),cpu.reg_read(UC_PPC_REG_5)
            pressed=(responses or {}).get((button,player))
            if pressed is None and player not in (0,1):
                state_values=(int.from_bytes(cpu.mem_read(SELF+0x2080,4),"big"),int.from_bytes(cpu.mem_read(SELF+0x2084,4),"big"))
                inferred=state_values.index(5) if 5 in state_values else 0
                pressed=(responses or {}).get((button,inferred),False)
            cpu.reg_write(UC_PPC_REG_3,1 if pressed else 0);cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))
        elif pc==0x80015994:
            cpu.reg_write(UC_PPC_REG_3,tick);cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))
        elif pc==0x800066C8:
            cpu.reg_write(UC_PPC_REG_3,1);cpu.reg_write(UC_PPC_REG_PC,cpu.reg_read(UC_PPC_REG_LR))
    m.cpu.hook_add(UC_HOOK_CODE,hook)
    ret=m.call(NAME,SELF)
    return ret,bytes(m.cpu.mem_read(SELF,0x3700)),bytes(m.cpu.mem_read(STATE,0x600)),calls,dep_calls

def main():
    elf=build();dol=Dol(ROOT/"baserom.dol");count=0
    actions=[(button,player) for player in (0,1) for button in range(5)]
    patterns=[()]+[(x,) for x in actions]+list(itertools.combinations(actions,2))
    for tick in (0,1):
      for a in range(6):
       for b in range(6):
        for presses in patterns:
         responses={key:1 for key in presses}
         x=run(dol,elf,False,a,b,tick,responses);y=run(dol,elf,True,a,b,tick,responses);count+=1
         left=(x[0],x[1],x[2],[(c[0],c[2:2+DEP_ARITY[c[0]]]) for c in x[4]],[(c[2],c[3]) for c in x[3] if c[3] in (0,1)])
         right=(y[0],y[1],y[2],[(c[0],c[2:2+DEP_ARITY[c[0]]]) for c in y[4]],[(c[2],c[3]) for c in y[3] if c[3] in (0,1)])
         if left != right:
            d=[i for i,(u,v) in enumerate(zip(x[1],y[1])) if u!=v]
            print(json.dumps({"state0":a,"state1":b,"tick":tick,"presses":presses,"returns":(x[0],y[0]),"root_diffs":[(hex(i),x[1][i],y[1][i]) for i in d[:12]],"original_calls":x[3][:20],"candidate_calls":y[3][:20],"original_deps":[(hex(c[0]),c[2:2+DEP_ARITY[c[0]]]) for c in x[4]],"candidate_deps":[(hex(c[0]),c[2:2+DEP_ARITY[c[0]]]) for c in y[4]]},default=str))
            return
    tracked = [ROOT / "research/func_80028768_candidates.cpp",
               ROOT / "research/func_80028768_test.ld",
               ROOT / "tools/experiment_func_80028768.py"]
    report = {
        "status": "passed",
        "suite": "func_80028768",
        "cases": count,
        "calls_compared": {"func_80028768": count},
        "per_function_addresses": {"func_80028768": ADDRESS},
        "comparison": "return value, 0x3700 root bytes, 0x600 game-state bytes, dependency call order/arguments, and input query order/arguments",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/f28768.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/f28768.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/func-80028768-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"input_pattern_cases_equal":count,"total":4032,"report":str(report_path.relative_to(ROOT))}))
if __name__=="__main__":main()

