"""Differential tests for normal damage arithmetic and Tom/Jerry hit reactions."""
import argparse
import hashlib
import json
import struct
import subprocess
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_CR, UC_PPC_REG_PC, UC_PPC_REG_FPR0
from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT, PowerPCMachine, begin_report
from research_player_damage import recover,setup_external
from verify_player_motion import ANIM,OWNER,bounded,f32,fpr,initialize_states,reset_registers

GLOBAL=0x81000000
DAMAGE_OWNER=GLOBAL+0x520
STATS=DAMAGE_OWNER+0x87bc

def reg(cpu,n,value):cpu.reg_write(UC_PPC_REG_0+n,value)
def word(cpu,a,v):cpu.mem_write(a,struct.pack('>I',v))
def floating(cpu,a,v):cpu.mem_write(a,struct.pack('>f',v))
def readfloat(cpu,a):return struct.unpack('>f',cpu.mem_read(a,4))[0]
def float_result(machine,name,*args):
    return f32(struct.unpack('>d',struct.pack('>Q',machine.call(name,*args)))[0])

def helper_build(zig):
    directory=ROOT/'build/research/player-damage-helper';directory.mkdir(parents=True,exist_ok=True)
    driver=directory/'main.cpp'
    driver.write_text('#include "player_damage.h"\nint main(int argc,char**argv){return wotw::player_damage_case(argc,argv);}\n',encoding='utf-8')
    native=directory/'player_damage.exe'
    command=[str(zig),'c++','-O2','-ffp-contract=off','-I',str(ROOT/'port'),
        str(ROOT/'port/player_damage.cpp'),str(driver),'-o',str(native)]
    subprocess.run(command,check=True)
    return native,command

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--native-exe',type=Path);group.add_argument('--zig',type=Path)
    args=parser.parse_args();report_path=ROOT/'build/pc/player-damage-verification.json';begin_report(report_path)
    command=None
    if args.native_exe:native,_,sha=validate_native_build(args.native_exe);scope='integrated_native'
    else:
        native,command=helper_build(args.zig.resolve(strict=True));sha=hashlib.sha256(native.read_bytes()).hexdigest();scope='standalone_actual_helper'
    def candidate(health=100,display=100,damage=0,defense=50,base=3,strength=50,state=9,reaction=0,side=0,enabled=1,steps=0,invul=0,dx=None,dz=None):
        values=(health,display,damage,defense,base,strength,state,reaction,side,enabled,steps,invul)
        if dx is not None:values+=dx,dz
        result=subprocess.run([str(native),'--player-damage-case',*[str(x) for x in values]],check=True,capture_output=True,text=True)
        return json.loads(result.stdout)
    original=recover();dol=Dol(ROOT/'baserom.dol')
    if original['dol_sha1']!='a88f43e9a1ca1e2c09ad48f106d9341825ac54ab':raise AssertionError('Unsupported source DOL')
    machine=PowerPCMachine(dol,{'strength':(0x8004746c,'fpr'),'external':(0x80038ebc,'gpr'),
        'damage':(0x80047590,None)})
    cpu=machine.cpu;initialize_states(cpu);hooks=setup_external(machine)
    word(cpu,0x801a5b44,GLOBAL)
    strength_cases=0
    for stat in (0,10,25,50,90,100,255):
        cpu.mem_write(DAMAGE_OWNER+0xb2d7,bytes((stat,)))
        for base in (0,1,3,5,20,255,65535):
            expected=float_result(machine,'strength',STATS,base)
            actual=f32(candidate(base=base,strength=stat)['strength'])
            if actual!=expected:raise AssertionError(f'Strength differs: {base,stat,actual,expected}')
            strength_cases+=1
    defense_cases=0;health_cases=0
    for defense in (0,10,25,50,90,100):
        for amount in (0,.001,2.25,3,5,20,99.999,100,200,65535):
            for health in (1,15,100):
                reset_registers(cpu);cpu.reg_write(UC_PPC_REG_CR,0)
                reg(cpu,29,DAMAGE_OWNER+0x10000);reg(cpu,30,STATS);reg(cpu,6,GLOBAL+0x30000)
                cpu.mem_write(DAMAGE_OWNER+0xb2d8,bytes((defense,)));floating(cpu,STATS+0x24,health);fpr(cpu,31,f32(amount))
                bounded(cpu,0x80047760,(0x800477c4,0x80047ae4))
                lethal=cpu.reg_read(UC_PPC_REG_PC)==0x800477c4
                actual=candidate(health=health,damage=amount,defense=defense)
                # f31 now holds the defense-adjusted original amount.
                # Read the FPR through the same raw register API as other suites.
                adjusted=f32(struct.unpack('>d',struct.pack('>Q',cpu.reg_read(UC_PPC_REG_FPR0+31)))[0])
                if f32(actual['defense'])!=adjusted:raise AssertionError(f'Defense differs {defense,amount,actual,adjusted}')
                expected_health=0 if lethal else readfloat(cpu,STATS+0x24)
                if f32(actual['health'])!=expected_health or actual['knocked_out']!=lethal or not actual['accepted']:
                    raise AssertionError(f'Health/KO branch differs {health,amount,defense,actual,expected_health,lethal}')
                if lethal:
                    # Execute the original zero/KO flag/timer stores before team results.
                    reset_registers(cpu);reg(cpu,29,DAMAGE_OWNER+0x10000);reg(cpu,30,STATS)
                    bounded(cpu,0x800477f0,(0x8004782c,))
                    if readfloat(cpu,STATS+0x24)!=0 or struct.unpack('>H',cpu.mem_read(DAMAGE_OWNER+0xb390,2))[0]!=300:
                        raise AssertionError('Original KO stores changed')
                health_cases+=1;defense_cases+=1
    for health,enabled in ((0,1),(100,0)):
        actual=candidate(health=health,damage=20,enabled=enabled)
        if actual['accepted'] or actual['knocked_out'] or actual['health']!=health:raise AssertionError('Rejected damage mutated state')
    original_gate_cases=0
    for gate in ('match_ended','match_exiting','not_alive','respawning','protected_state'):
        for address in (GLOBAL+0x3d8d0,GLOBAL+0x3d8d4,GLOBAL+0x3d8c4):word(cpu,address,0)
        cpu.mem_write(STATS,b'\0'*0x34);floating(cpu,STATS+0x24,100)
        word(cpu,DAMAGE_OWNER+0xb38c,1);cpu.mem_write(DAMAGE_OWNER+0xb90a,b'\xff\xff')
        cpu.mem_write(DAMAGE_OWNER+0xb36c,b'\0')
        if gate=='match_ended':word(cpu,GLOBAL+0x3d8d0,1)
        elif gate=='match_exiting':word(cpu,GLOBAL+0x3d8d4,1)
        elif gate=='not_alive':word(cpu,DAMAGE_OWNER+0xb38c,0)
        elif gate=='respawning':cpu.mem_write(DAMAGE_OWNER+0xb90a,b'\0\x05')
        else:cpu.mem_write(DAMAGE_OWNER+0xb36c,b'\x01')
        fpr(cpu,1,20);machine.call('damage',STATS,1)
        actual=candidate(damage=20,enabled=0)
        if readfloat(cpu,STATS+0x24)!=actual['health'] or actual['accepted']:raise AssertionError(f'Original damage gate differs: {gate}')
        original_gate_cases+=1
    for address in (GLOBAL+0x3d8d0,GLOBAL+0x3d8d4,GLOBAL+0x3d8c4):word(cpu,address,0)
    trailing_cases=0
    for health,display in ((100,100),(50,100),(99.95,100),(50.05,50),(0,100),(0,0),(.01,0)):
        for steps in (0,1,2,30,101):
            current=f32(display)
            for _ in range(steps):
                reset_registers(cpu);reg(cpu,29,STATS);floating(cpu,STATS+0x24,health);floating(cpu,STATS+0x2c,current)
                bounded(cpu,0x80047270,(0x800472a4,));current=readfloat(cpu,STATS+0x2c)
            # Damage zero lets the test isolate display arithmetic at this health.
            actual=candidate(health=health,display=display,steps=steps)
            if f32(actual['display'])!=current:raise AssertionError(f'Trailing fill differs {health,display,steps,actual,current}')
            trailing_cases+=1
    reaction_cases=0;clip_cases=0
    for state in range(76):
        for reaction,side in ((0,0),(0,1),(1,0),(2,0),(7,0)):
            cpu.mem_write(ANIM+0x7e04,bytes((state,)));cpu.mem_write(ANIM+0x7dfc,b'\0'*4)
            bit=side if reaction==0 else original['reactions'][reaction]['input_bit']
            word(cpu,ANIM+0x7df4,1<<bit)
            expected=machine.call('external',ANIM,255)
            actual=candidate(state=state,reaction=reaction,side=side)
            if actual['state']!=expected or actual['reaction_accepted']!=(expected!=255):raise AssertionError(f'Reaction differs {state,reaction,side,actual,expected}')
            if expected!=255:
                record=original['states'][expected]
                if (actual['clip'],actual['next'])!=(record['clip'],record['next']):raise AssertionError('Reaction clip/next differs')
                force=original['reactions'][reaction]['force'];expected_force=[f32(force[0]*3),force[1],f32(force[2]*3)]
                if [f32(x) for x in actual['force']]!=expected_force:raise AssertionError('Reaction force scales differ')
                clip_cases+=1
            reaction_cases+=1
    timer_cases=0
    for seconds in (0,.001,f32(1/60),.4,1,2):
        for steps in (0,1,2,24,60,122):
            value=f32(seconds)
            for _ in range(steps):
                reset_registers(cpu);reg(cpu,31,ANIM);floating(cpu,ANIM+0x7de8,value)
                bounded(cpu,0x8003b1c0,(0x8003b218,));value=readfloat(cpu,ANIM+0x7de8)
            actual=candidate(steps=steps,invul=seconds)
            if f32(actual['invulnerability'])!=value:raise AssertionError(f'Invulnerability clock differs {seconds,steps,actual,value}')
            timer_cases+=1
    for state in (20,21,23,24):
        reset_registers(cpu);reg(cpu,31,ANIM);reg(cpu,10,state)
        bounded(cpu,0x8003554c,(0x80035570,))
        if f32(candidate(state=state)['invulnerability_start'])!=readfloat(cpu,ANIM+0x7de8):raise AssertionError('Hit invulnerability grant differs')
    exit_grant_cases=0
    for outgoing,incoming in ((9,20),(20,9),(21,23),(23,24),(24,9),(12,20)):
        reset_registers(cpu);reg(cpu,31,ANIM);reg(cpu,29,incoming)
        cpu.mem_write(ANIM+0x7e04,bytes((outgoing,)));word(cpu,OWNER+0xb3e0,0)
        floating(cpu,ANIM+0x7de8,.12345)
        bounded(cpu,0x80035510,(0x8003554c,0x800356bc))
        grants=cpu.reg_read(UC_PPC_REG_PC)==0x8003554c
        if grants!=bool(original['states'][outgoing]['flags']&0x400) or cpu.reg_read(UC_PPC_REG_0+10)!=outgoing or cpu.reg_read(UC_PPC_REG_0+29)!=incoming:
            raise AssertionError('Original invulnerability is not using outgoing state')
        if grants:
            bounded(cpu,0x8003554c,(0x80035570,))
            if readfloat(cpu,ANIM+0x7de8)!=f32(candidate(state=outgoing)['invulnerability_start']):raise AssertionError('Outgoing-state invulnerability duration differs')
        elif readfloat(cpu,ANIM+0x7de8)!=f32(.12345):raise AssertionError('Entry unexpectedly changed hit timer')
        exit_grant_cases+=1
    def skip(uc,address,size,user):uc.reg_write(UC_PPC_REG_PC,address+4)
    hooks.extend(cpu.hook_add(UC_HOOK_CODE,skip,begin=a,end=a) for a in (0x80035a70,0x80035a8c))
    defeat_cases=0;state_binding_cases=0
    for state in range(76):
        reset_registers(cpu);reg(cpu,31,ANIM);reg(cpu,29,state)
        word(cpu,OWNER+0xb3e0,0x8000)
        bounded(cpu,0x800359ec,(0x80035a90,))
        expected=cpu.reg_read(UC_PPC_REG_0+29);actual=candidate(state=state)
        if actual['defeat_state']!=expected:raise AssertionError(f'Original defeat remap differs {state,actual,expected}')
        record=original['states'][state]
        if (actual['current_clip'],actual['current_next'])!=(record['clip'],record['next']):raise AssertionError(f'Original state binding differs {state,actual,record}')
        defeat_cases+=1;state_binding_cases+=1
    force_cases=0
    for reaction in (0,1,2,3,5,7):
        for dx,dz in ((1,0),(0,1),(-.6,.8),(.70710677,-.70710677),(.12345,.7654)):
            for steps in (0,1,2,30,120):
                reset_registers(cpu);floating(cpu,0x81fff008,dx);floating(cpu,0x81fff00c,0);floating(cpu,0x81fff010,dz)
                bounded(cpu,0x80036e94,(0x80036ec4,))
                reg(cpu,31,ANIM);reg(cpu,30,0x8017e3e0+reaction*28)
                word(cpu,ANIM+0x848,0x81320000);word(cpu,0x81320000,OWNER)
                bounded(cpu,0x80037404,(0x80037450,))
                original_force=[readfloat(cpu,OWNER+0xb2dc+i*4) for i in range(3)]
                for _ in range(steps):
                    reset_registers(cpu);reg(cpu,31,OWNER+0x10000)
                    cpu.mem_write(0x81fff070,b'\0'*12)
                    bounded(cpu,0x80041e8c,(0x80041ef4,))
                stepped_force=[readfloat(cpu,OWNER+0xb2dc+i*4) for i in range(3)]
                actual=candidate(reaction=reaction,steps=steps,dx=dx,dz=dz)
                if [f32(x) for x in actual['force_started']]!=original_force or [f32(x) for x in actual['force_stepped']]!=stepped_force:
                    raise AssertionError(f'Original force compose/damping differs {reaction,dx,dz,steps,actual,original_force,stepped_force}')
                force_cases+=1
    malformed=[]
    good=['100','100','3','50','3','50','9','0','0','1','0','0']
    for index,value in ((0,'nan'),(0,'101'),(0,'-1'),(1,'inf'),(2,'-1'),(3,'101'),(4,'65536'),(5,'256'),(6,'76'),(7,'11'),(8,'2'),(9,'2'),(10,'10001'),(11,'nan'),(11,'61'),(3,'1.5'),(4,'+3')):
        params=good.copy();params[index]=value;malformed.append(params)
    malformed.extend((good[:-1],good+['extra']))
    for params in malformed:
        result=subprocess.run([str(native),'--player-damage-case',*params],capture_output=True)
        if result.returncode!=25:raise AssertionError(f'Malformed damage args accepted: {params}')
    report={'status':'passed','scope':scope,'native_executable_sha256':sha,'dol_sha1':original['dol_sha1'],
        'strength_cases':strength_cases,'defense_cases':defense_cases,'health_and_ko_cases':health_cases,
        'trailing_cases':trailing_cases,'external_reaction_cases':reaction_cases,'clip_bindings':clip_cases,
        'invulnerability_clock_cases':timer_cases,'malformed_cases':len(malformed),
        'defeat_remap_cases':defeat_cases,'all_state_clip_next_bindings':state_binding_cases,
        'original_damage_gate_cases':original_gate_cases,
        'force_composition_damping_cases':force_cases,
        'outgoing_state_invulnerability_cases':exit_grant_cases,
        'source_sha256':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in
            (ROOT/'port/player_damage.h',ROOT/'port/player_damage.cpp',Path(__file__),ROOT/'tools/research_player_damage.py')},
        'scope_notes':['Normal unarmed arithmetic; caller supplies match/alive/respawn/invulnerability gates.',
            'Original external dispatch executes with only rotation/object/audio/effect output calls bypassed.',
            'Knockout zero/flag/timer stores checked; original teams, respawn/results screens are not ported.'],
        'compile_command':command}
    report_path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
