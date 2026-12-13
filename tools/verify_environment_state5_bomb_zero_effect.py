"""Differentially verify the first timer-zero bomb effect dispatch."""
import hashlib, json, random, struct, sys
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC, UC_PPC_REG_17, UC_PPC_REG_18, UC_PPC_REG_31
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func80031FBCState5BombZeroInitialEffect"
START, SERVICE = 0x80032610, 0x8004DFCC
ENVOBJ, GAME, CTX, OWNER = 0x81300000, 0x81400000, 0x81500000, 0x81501000
GAMEGLOBAL, EFFECT_CONST = 0x801A5B44, 0x800F37C0
REPORT = ROOT / "build/research/environment-state5-bomb-zero-effect-verification.json"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def setup(machine, arena_mode, owner_kind, seed, trace):
    c=machine.cpu
    for i in range(32): c.reg_write(UC_PPC_REG_0+i, (0xB1000000 | (i<<12) | seed)&0xffffffff)
    c.reg_write(UC_PPC_REG_1, STACK); c.reg_write(UC_PPC_REG_LR, STOP); c.reg_write(UC_PPC_REG_MSR,0x2000)
    c.mem_write(ENVOBJ, bytes(0x1C00)); c.mem_write(ENVOBJ+0x1B94, struct.pack('>I',OWNER))
    c.mem_write(CTX, bytes(0x600)); c.mem_write(CTX+0x5BD, bytes([arena_mode]))
    c.mem_write(OWNER, bytes(0x100)); c.mem_write(OWNER+0x85, bytes([owner_kind]))
    c.mem_write(GAMEGLOBAL, struct.pack('>I',GAME)); c.mem_write(GAME+0x518, struct.pack('>I',CTX))
    c.mem_write(GAME+0x2D888, struct.pack('>I',0x8140ABCD))
    c.reg_write(UC_PPC_REG_3,ENVOBJ)
    # The original function reaches this call with r31 = object and r17 = global base.
    if machine.functions.get('original'):
        c.reg_write(UC_PPC_REG_17,0x801A0000); c.reg_write(UC_PPC_REG_18,0x800F0000); c.reg_write(UC_PPC_REG_31,ENVOBJ)
    c.hook_add(UC_HOOK_CODE, lambda cpu, address, size, data: (trace.append((tuple(cpu.reg_read(UC_PPC_REG_3+i) for i in range(7)),cpu.reg_read(UC_PPC_REG_FPR1))),cpu.reg_write(UC_PPC_REG_PC,STOP)), begin=SERVICE,end=SERVICE)
    c.ctl_flush_tb(); c.emu_start(START if 'original' in machine.functions else machine.symbols[NAME], STOP, count=2000)
    if c.reg_read(UC_PPC_REG_PC)!=STOP: raise AssertionError('did not stop at effect dispatch')
    return trace[-1]
def main():
    REPORT.parent.mkdir(parents=True,exist_ok=True); REPORT.write_text('{"status":"not_verified"}\n')
    dol=Dol(ROOT/'baserom.dol'); zig,linker=load_default_tools(); elf,commands=compile_cpp(zig,linker,'environment_state5_bomb_zero_effect')
    original=PowerPCMachine(dol,{'original':(START,None)}); candidate=PowerPCMachine(dol,{NAME:(0,None)},elf=elf)
    rng=random.Random(0x32610); cases=0
    for arena_mode in (0,1,6,7,8,255):
        for owner_kind in (0,5,6,7,255):
            traces=[[],[]]
            want=setup(original,arena_mode,owner_kind,cases,traces[0]); got=setup(candidate,arena_mode,owner_kind,cases,traces[1])
            if want!=got: raise AssertionError(f'mode={arena_mode} kind={owner_kind}: {want} != {got}')
            cases+=1
    # Random non-special values exercise the equality checks without widening claims.
    for _ in range(32):
        arena_mode=rng.randrange(256); owner_kind=rng.randrange(256); traces=[[],[]]
        want=setup(original,arena_mode,owner_kind,cases,traces[0]); got=setup(candidate,arena_mode,owner_kind,cases,traces[1])
        if want!=got: raise AssertionError(f'random case {cases}: {want} != {got}')
        cases+=1
    src=ROOT/'research/environment_state5_bomb_zero_effect.cpp'; ld=ROOT/'research/environment_state5_bomb_zero_effect.ld'; vf=Path(__file__)
    report={'status':'passed','dol_sha1':dol.sha1,'cases':cases,'scope':'Original func_80031FBC timer-zero state-5 branch from 0x80032610 through the initial 0x8004DFCC effect-spawn call. Verifies arena/context and owner-subtype selection of r8, all integer call arguments, and f1 scale against the pristine DOL. Later object/audio/player iteration and arena-specific effects are excluded.','candidate_symbol':NAME,'isolated_dependency':'effect spawn at 0x8004DFCC; intercepted at call boundary','source_sha256':{'baserom.dol':sha(ROOT/'baserom.dol'),str(src.relative_to(ROOT)):sha(src),str(ld.relative_to(ROOT)):sha(ld),str(vf.relative_to(ROOT)):sha(vf)},'elf_path':str(elf.relative_to(ROOT)),'elf_sha256':sha(elf),'compile_commands':commands}
    REPORT.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps({'status':'passed','cases':cases,'report':str(REPORT)},indent=2))
if __name__=='__main__': main()


