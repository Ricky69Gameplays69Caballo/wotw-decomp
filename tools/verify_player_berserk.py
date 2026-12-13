"""Differential checks for normal Tom/Jerry berserk and native preview routing."""
import argparse
import hashlib
import json
import re
import struct
import tempfile
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_PC
from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT, PowerPCMachine, begin_report
from verify_player_motion import ANIM,OWNER,TABLE,bounded,f32,fpr,initialize_states,original_frame,reset_registers
from verify_textures import run,read_png

STATS=OWNER+0x87bc
GLOBAL=OWNER-0x520

def reg(cpu,n,value):cpu.reg_write(UC_PPC_REG_0+n,value)
def word(cpu,a,v):cpu.mem_write(a,struct.pack('>I',v))
def floating(cpu,a,v):cpu.mem_write(a,struct.pack('>f',v))
def readword(cpu,a):return struct.unpack('>I',cpu.mem_read(a,4))[0]
def readfloat(cpu,a):return struct.unpack('>f',cpu.mem_read(a,4))[0]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-exe',type=Path,required=True)
    args=parser.parse_args();report_path=ROOT/'build/pc/player-berserk-verification.json';begin_report(report_path)
    native,_,sha=validate_native_build(args.native_exe);assets=ROOT/'game/assets/files'
    dol=Dol(ROOT/'baserom.dol')
    machine=PowerPCMachine(dol,{'state':(0x800394bc,'gpr'),'start':(0x80046e70,None),'end':(0x80046d38,None),'score':(0x80046fc4,None)})
    cpu=machine.cpu;initialize_states(cpu)
    info=0x81330000;settings=0x81320000;sfx=0x81310000
    word(cpu,0x801a5b44,GLOBAL);word(cpu,GLOBAL+0x518,settings);word(cpu,GLOBAL+0x2d888,sfx)
    word(cpu,GLOBAL+0x2d8d8,0);word(cpu,ANIM+0x834,OWNER);word(cpu,ANIM+0x84c,info)
    # Only platform side effects are bypassed: texture reset, powerup/carried-object
    # cleanup, SFX submission, sound, and lighting setters. All stats arithmetic,
    # branches, the complete transition function and Start/End bodies execute.
    skipped=(0x80046eb8,0x80046ed0,0x80046f00,0x80046f18,0x80046f20,
             0x80046da0,0x80046dd0,0x80046dd8,0x8003974c)
    hooks=[]
    def skip(uc,address,size,user):uc.reg_write(UC_PPC_REG_PC,address+4)
    for a in skipped:hooks.append(cpu.hook_add(UC_HOOK_CODE,skip,begin=a,end=a))
    constants={hex(a):list(struct.unpack('>fff',dol.read(a,12))) for a in (0x800f4fa8,0x800f4fb4)}
    if constants!={'0x800f4fa8':[1,0,0],'0x800f4fb4':[0,-1,0]}:raise AssertionError('Original effect light changed')
    record=bytes(cpu.mem_read(TABLE+40*14,14))
    if (record[9],record[8])!=(57,9):raise AssertionError('Berserk animation binding changed')
    if struct.unpack('>I',dol.read(0x800fc960,4))[0]!=60:raise AssertionError('Expected NTSC 60Hz source')
    if dol.read(0x8004fc70,4)!=bytes.fromhex('3800003a'):raise AssertionError('Effect startup delay changed')
    def candidate(meter=100,active=False,ticks=0,delay=0,state=9,request=True,steps=0,points=0,stat=50):
        return json.loads(run(native,'--player-berserk-case',meter,int(active),ticks,delay,state,int(request),steps,points,stat))
    def setup(meter,active,ticks=0,delay=0):
        cpu.mem_write(STATS,b'\0'*0x34);floating(cpu,STATS+0x18,meter);word(cpu,STATS+0x1c,int(active))
        cpu.mem_write(STATS+0x20,struct.pack('>H',ticks));cpu.mem_write(sfx+0x78,bytes((delay,)))
        cpu.mem_write(OWNER+0xb383,b'\0');cpu.mem_write(OWNER+0xb3ec,b'\0')
    gates=0
    for character in (0,1):
        cpu.mem_write(info+3,bytes((character,)));cpu.mem_write(OWNER+0xb383,bytes((character,)))
        for state in range(76):
            for meter,active in ((0,False),(99.999,False),(100,False),(100,True)):
                setup(meter,active);cpu.mem_write(OWNER+0xb383,bytes((character,)))
                cpu.mem_write(ANIM+0x7e04,bytes((state,)));floating(cpu,ANIM+0x7dec,0);word(cpu,ANIM+0x7dfc,0)
                reset_registers(cpu);reg(cpu,31,ANIM);reg(cpu,11,OWNER+0x10000);reg(cpu,23,0);reg(cpu,24,1<<15)
                bounded(cpu,0x800388ec,(0x80038958,));mask=cpu.reg_read(UC_PPC_REG_0+24)
                expected=machine.call('state',ANIM,0,0,mask,255)
                actual=candidate(meter=meter,active=active,state=state)
                if actual['next']!=expected or actual['active']!=bool(readword(cpu,STATS+0x1c)):
                    raise AssertionError(f'Activation differs {character,state,meter,active}: {actual}, {expected}')
                if actual['started'] and actual['ticks']!=struct.unpack('>H',cpu.mem_read(STATS+0x20,2))[0]:raise AssertionError('Original startup timer differs')
                gates+=1
    scores=0
    for stat in (0,25,50,90,100,255):
        for active in (False,True):
            for meter in (0,50,99.5,100):
                for points in (0,.5,3,20,100):
                    setup(meter,active);cpu.mem_write(OWNER+0xb2d9,bytes((stat,)))
                    fpr(cpu,1,points);machine.call('score',STATS)
                    actual=candidate(meter=meter,active=active,request=False,points=points,stat=stat)
                    if f32(actual['meter'])!=readfloat(cpu,STATS+0x18):raise AssertionError('Original meter scoring differs')
                    scores+=1
    timers=0
    for active in (False,True):
        for timer in (0,1,2,58,899,900):
            for steps in (0,1,2,58,900,901):
                if not active and timer:continue
                setup(100,active,timer);expired=0
                for _ in range(steps):
                    reset_registers(cpu);reg(cpu,29,STATS);reg(cpu,30,0);reg(cpu,31,0)
                    try:bounded(cpu,0x800472a4,(0x800472e0,))
                    except Exception as error:raise AssertionError(f'PPC timer harness at {cpu.reg_read(UC_PPC_REG_PC):#x}; registers '+str([hex(cpu.reg_read(UC_PPC_REG_0+i)) for i in range(32)])) from error
                    expired+=bool(cpu.reg_read(UC_PPC_REG_0+31)&0x80000000)
                actual=candidate(active=active,ticks=timer,request=False,steps=steps)
                expected=(bool(readword(cpu,STATS+0x1c)),struct.unpack('>H',cpu.mem_read(STATS+0x20,2))[0],readfloat(cpu,STATS+0x18),expired)
                if (actual['active'],actual['ticks'],actual['meter'],actual['expired'])!=expected:raise AssertionError(f'Original timer expiry differs: {active,timer,steps,actual,expected}')
                timers+=1
    delay_cases=0
    for delay in (1,2,57,58):
        for steps in (0,1,2,57,58):
            value=delay
            for _ in range(steps):
                cpu.mem_write(sfx+0x78,bytes((value,)));reset_registers(cpu);reg(cpu,31,sfx);reg(cpu,29,0)
                bounded(cpu,0x8005579c,(0x80055878,0x800557c0));value=cpu.mem_read(sfx+0x78,1)[0]
            actual=candidate(active=True,ticks=900,delay=delay,request=False,steps=steps)
            if actual['light_delay']!=value:raise AssertionError('Original effect delay differs')
            delay_cases+=1
    clocks=0;lengths={}
    for character in json.loads(run(native,'--character-animations',assets))['characters']:
        frames=next(x['source_frames'] for x in character['clips'] if x['id']==57);lengths[character['name']]=frames
        value=0.0
        for _ in range(frames*2+3):
            expected=original_frame(cpu,40,value,frames,0)
            # Same source-clock helper; the new activation integration also checks its end.
            actual=json.loads(run(native,'--player-punch-case',0,value,0,frames))['frame_next']
            if f32(actual)!=expected:raise AssertionError('Activation clock differs')
            value=expected;clocks+=1
    native_output=run(native,'--player-berserk-test',assets);match=re.search(r'checks passed: (\d+)',native_output)
    if not match or int(match.group(1))<56:raise AssertionError(native_output)
    windows={}
    for command in ('--player-berserk-window-test','--player-jerry-berserk-window-test','--quick-berserk-window-test'):
        output=ROOT/'build/research'/(command[2:]+'.png');windows[command]=run(native,command,assets,output).strip()
        if 'G refill and Q berserk routing passed' not in windows[command] or read_png(output)[:2]!=(1180,650):raise AssertionError('Win32 berserk route failed')
    rejected=0;valid=['100','0','0','0','9','1','0','0','50']
    for index,bad in ((0,'nan'),(0,'-1'),(0,'101'),(1,'2'),(1,'-1'),(2,'901'),(3,'59'),(4,'76'),(4,'+9'),(5,'2'),(6,'1001'),(7,'inf'),(7,'-1'),(8,'256'),(8,'4294967296'),(8,'1x')):
        values=valid.copy();values[index]=bad;run(native,'--player-berserk-case',*values,expected_code=25);rejected+=1
    run(native,'--player-berserk-case',expected_code=25);rejected+=1
    with tempfile.TemporaryDirectory(prefix='wotw-berserk-') as folder:
        for bad in ('2,0','0,nan','0,-1','0,16.01','0,1,2'):
            run(native,'--export-player-berserk',assets,bad,Path(folder)/'bad.png',expected_code=25);rejected+=1
    sources=['tools/verify_player_berserk.py','tools/research_player_berserk.py','tools/verify_player_motion.py','tools/ppc_harness.py',
             'port/player_motion.cpp','port/player_motion.h','port/kitchen_map.cpp','port/kitchen_map.h','port/texture_window.cpp','port/gmf_textures.h','port/frontend.cpp','port/core_host.cpp']
    paths=['GFX/KITCHEN/kitchen_map.bin','GFX/KITCHEN/KITCHEN.gmf','GFX/KITCHEN/healthy.gmf']
    paths+=['GFX/CAST/'+p+s for p in ('TOM/tom','JERRY/JERRY') for s in ('.GCD','.wcm','.wca','.wcb')]
    report=dict(status='passed',dol_sha1=dol.sha1,executable_sha256=sha,activation=dict(state=40,clip=57,next=9),source_frames=lengths,
                activation_cases=gates,score_cases=scores,timer_cases=timers,effect_delay_cases=delay_cases,clock_cases=clocks,
                control_checks=int(match.group(1)),window_verified=True,windows=windows,malformed_cases_rejected=rejected,light_constants=constants,
                source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
                assets={p:hashlib.sha256((assets/p).read_bytes()).hexdigest() for p in paths},
                scope='Normal unarmed Tom/Jerry: original full-meter activation gate, transition/clip, score formula, start timer and zero-before-decrement expiry, SFX delay and red light constants; native per-actor input/reset/pause/switch and Win32 routes. G is a preview-only refill. Software lighting uses existing preview weights, not a complete GX light/material/particle port. Actual combat scoring, hits, damage, knockback and audio remain unfinished. The separate B3EC mode is not the berserk flag and does not change normal punch combo timing here.')
    report_path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'Berserk passed: {gates} original activation gates, {scores} scoring cases, {timers} timer cases, {delay_cases} effect delays, {clocks} clocks, {match.group(1)} native checks, three Win32 routes.')

if __name__=='__main__':main()
