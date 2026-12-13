"""Differentially verify native unarmed contact helpers against bounded original PPC."""
import argparse
import functools
import hashlib
import json
import random
import struct
from pathlib import Path

from unicorn.ppc_const import UC_PPC_REG_31
from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT, PowerPCMachine, begin_report
from research_player_combat import (ANIM, STATES, IDENTITY, original_active, original_contact,
    original_bypass, original_invulnerable, load_character, original_socket, original_side,
    original_invulnerable_attempt,original_single_target,TARGET,recover)
from verify_player_motion import bounded, reset_registers, f32
from verify_textures import run


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--native-exe',type=Path)
    group.add_argument('--probe-exe',type=Path,help='Isolated helper binary; does not establish game integration')
    args=parser.parse_args()
    integrated=args.native_exe is not None
    report_path=ROOT/('build/pc/player-combat-verification.json' if integrated else 'build/research/player-combat-probe-verification.json')
    begin_report(report_path)
    if integrated:native,_,sha=validate_native_build(args.native_exe)
    else:
        native=args.probe_exe.resolve(strict=True)
        sha=hashlib.sha256(native.read_bytes()).hexdigest()
    dol=Dol(ROOT/'baserom.dol')
    machine=PowerPCMachine(dol,{'invulnerable':(0x8003c0ac,'gpr'),'connect':(0x80036b48,'gpr'),'target':(0x8004417c,None)})
    cpu=machine.cpu
    recovered=recover()

    @functools.lru_cache(None)
    def candidate(character=0,state=0,frame=3,consumed=0,disabled=0,target=(0,0,0),center=(0,0,0),previous=111,flags=0,target_state=9,timer=0):
        floats=lambda values:[format(v,'.9g') for v in values]
        return json.loads(run(native,'--player-combat-case',character,state,format(frame,'.9g'),consumed,disabled,
                              *floats(target),*floats(center),previous,flags,target_state,format(timer,'.9g')))

    windows=0
    for character,name in ((0,'Tom'),(1,'Jerry')):
        info=recovered['characters'][name]
        for state in STATES:
            entry=info['windows'][str(state)]
            frames=sorted(set([0,.5,1,1.5,2,2.5,3,3.5,4,7,7.5,8,9,9.5,10,10.5,13,13.5,14,29,29.5,30,30.5,31]
                +[entry['first']-.5,entry['first'],entry['last'],entry['last']+.5,entry['last']+1]))
            for frame in frames:
                for consumed,disabled in ((0,0),(1,0),(0,1),(1,1)):
                    actual=candidate(character,state,frame,consumed,disabled)
                    expected=original_active(cpu,character,state,frame,consumed,disabled)
                    if actual['active']!=expected:raise AssertionError(f'Contact gate mismatch {character,state,frame,consumed,disabled}')
                    for key in ('first','last','side','joint','type'):
                        if actual[key]!=entry[key]:raise AssertionError(f'Original attack binding mismatch {character,state,key}')
                    radius=info['body_radius']+recovered['belly_extra_radius'] if state in (28,29) else recovered['punch_radius']
                    if f32(actual['radius'])!=f32(radius):raise AssertionError('Attack sphere radius mismatch')
                    if f32(actual['target_radius'])!=recovered['characters']['Tom' if character else 'Jerry']['body_radius']:
                        raise AssertionError('Body collision initializer differs')
                    windows+=1
    print(f'Original contact frame gates: {windows}',flush=True)

    invulnerability=0
    for state in range(76):
        for timer in (-1,0,.00001,.4,1):
            for bypass in (False,True):
                # type1 after successfultype0 is the exact original bypass condition.
                actual=candidate(state=1,previous=0 if bypass else 111,target_state=state,timer=timer)
                expected=original_invulnerable(machine,state,timer,bypass)
                if actual['invulnerable']!=expected:raise AssertionError(f'Target invulnerability differs {state,timer,bypass}')
                invulnerability+=1
    bypasses,resets=0,0
    for previous in (0,1,2,3,111):
        for state,current in ((0,0),(1,1),(2,2),(29,3)):
            for flags in (0,0x20,0x200,0x220):
                actual=candidate(state=state,previous=previous,flags=flags)
                if actual['bypass']!=original_bypass(cpu,previous,current,flags):raise AssertionError('Successful-chain invulnerability bypass differs')
                bypasses+=1
                for consumed in (0,1):
                    actual=candidate(state=state,previous=previous,flags=flags,consumed=consumed)
                    reset_registers(cpu);cpu.reg_write(UC_PPC_REG_31,ANIM)
                    cpu.mem_write(ANIM+0x92b,bytes((previous,)))
                    cpu.mem_write(ANIM+0x7dfc,struct.pack('>I',flags|0x20 if consumed else flags&~0x20))
                    bounded(cpu,0x800354e8,(0x80035510,))
                    expected_previous=cpu.mem_read(ANIM+0x92b,1)[0]
                    expected_flags=struct.unpack('>I',cpu.mem_read(ANIM+0x7dfc,4))[0]
                    # Consumed is a separate portable field, while original stores it at0x20.
                    if actual['restart_previous']!=expected_previous or (actual['restart_flags']&~0x20)!=(expected_flags&~0x20):
                        raise AssertionError('New-animation prior-hit reset differs')
                    resets+=1
    print(f'Original target invulnerability: {invulnerability}; combo bypasses {bypasses}, resets {resets}',flush=True)
    blocked_attempts,target_selections=0,0
    # Keep whole-function translations separate from instruction-bounded blocks;
    # cached Unicorn translations from a whole call can cross a later stop hook.
    pair_machine=PowerPCMachine(dol,{'connect':(0x80036b48,'gpr'),'target':(0x8004417c,None)})
    for position in ((0,4.3,10),(0,4.3,10000),(0,4.3,-10000),(10000,4.3,0)):
        for state,timer in ((40,0),(20,0),(9,.4)):
            if not original_invulnerable_attempt(pair_machine,position,state,timer):
                raise AssertionError('Original invulnerable selected target must consume attack even outside contact radius')
            blocked_attempts+=1
        for facing in ((0,0,1),(1,0,0),(0,0,-1),(-1,0,0)):
            if original_single_target(pair_machine,position,facing)!=TARGET:
                raise AssertionError('Normal single-opponent original target selection differs')
            target_selections+=1

    contacts=0
    rng=random.Random(0x544A4849)
    for character in (0,1):
        for state in (0,29):
            radius=f32(candidate(character,state)['radius']);target_radius=f32(candidate(character,state)['target_radius'])
            total=f32(radius+target_radius)
            cases=[((0,0,0),(f32(total+delta),0,0)) for delta in (-.01,-.00001,0,.00001,.01)]
            cases+=[((0,0,0),(0,f32(total+delta),0)) for delta in (-.00001,0,.00001)]
            cases+=[(tuple(f32(rng.uniform(-150,150)) for _ in range(3)),tuple(f32(rng.uniform(-150,150)) for _ in range(3))) for _ in range(30)]
            cases+=[((0,0,0),(3,4,0)),((0,0,0),(0,0,0)),((200,100,-90),(200,100,-90))]
            for target,center in cases:
                actual=candidate(character,state,target=target,center=center)
                expected=original_contact(cpu,center,radius,target,target_radius)
                if actual['contact']!=expected:raise AssertionError(f'Original 3D contact sphere differs {character,state,target,center}')
                contacts+=1

    sockets,references,max_error=0,0,0.0
    for character,name in ((0,'Tom'),(1,'Jerry')):
        snapshot,path=load_character(character)
        for state in (0,1,2):
            entry=recovered['characters'][name]['windows'][str(state)]
            for n in range(20):
                matrix=list(IDENTITY) if n==0 else [f32(rng.uniform(-1.5,1.5)) for _ in range(16)]
                for k in (3,7,11):matrix[k]=0
                matrix[15]=1
                expected=original_socket(snapshot,entry['joint'],entry['side'],matrix)
                actual=json.loads(run(native,'--player-combat-socket',character,state,*[format(v,'.9g') for v in matrix]))['local']
                error=max(abs(f32(actual[a])-expected[a]) for a in range(3))
                max_error=max(max_error,error)
                if error>0:raise AssertionError(f'Original hand socket transform differs {character,state,n}: {error}')
                sockets+=1
        for reference in (0,1):
            joint=recovered['characters'][name]['socket_joints'][reference+7]
            for n in range(20):
                matrix=list(IDENTITY) if n==0 else [f32(rng.uniform(-1.5,1.5)) for _ in range(16)]
                for k in (3,7,11):matrix[k]=0
                matrix[15]=1
                expected=original_socket(snapshot,joint,reference+7,matrix)
                actual=json.loads(run(native,'--player-combat-reference',character,reference,*[format(v,'.9g') for v in matrix]))
                error=max(abs(f32(actual['local'][a])-expected[a]) for a in range(3))
                if error>0 or actual['joint']!=joint:raise AssertionError('Original reaction reference socket differs')
                references+=1
    sides=0
    cases=[((0,0,0),(0,1,0),(0,-1,0)),((0,0,0),(0,0,0),(0,0,0))]
    cases+=[tuple(tuple(f32(rng.uniform(-100,100)) for _ in range(3)) for _ in range(3)) for _ in range(100)]
    for attack,reference7,reference8 in cases:
        actual=json.loads(run(native,'--player-combat-side',*[format(v,'.9g') for point in (attack,reference7,reference8) for v in point]))['side']
        if actual!=original_side(cpu,attack,reference7,reference8):raise AssertionError('Original reaction reference-distance selector differs')
        sides+=1
    print(f'Original contact spheres {contacts}; socket matrices {sockets}, max error {max_error}',flush=True)

    unsupported=0
    for state in (3,7,8,9,12,13,14,15,20,21,23,24,40,71,75):
        for character in (0,1):
            result=candidate(character,state)
            if result['active'] or result['hit'] or result['supported']:raise AssertionError('Unsupported attack enabled')
            unsupported+=1
    rejected=0
    valid=['0','0','3','0','0','0','0','0','0','0','0','111','0','9','0']
    for index,bad in ((0,'2'),(0,'-1'),(0,'+0'),(1,'76'),(2,'nan'),(2,'inf'),(2,'-1'),(2,'65536'),(3,'2'),(4,'2'),(5,'inf'),(8,'nan'),(11,'256'),(12,'4294967296'),(13,'76'),(14,'nan')):
        values=valid.copy();values[index]=bad
        run(native,'--player-combat-case',*values,expected_code=25);rejected+=1
    run(native,'--player-combat-case',expected_code=25);rejected+=1
    run(native,'--player-combat-socket','0','29',*IDENTITY,expected_code=25);rejected+=1
    matrix=list(IDENTITY);matrix[0]='nan'
    run(native,'--player-combat-socket','0','0',*matrix,expected_code=25);rejected+=1
    sources=['port/player_combat.cpp','port/player_combat.h','tools/research_player_combat.py','tools/verify_player_combat.py',
        'tools/ppc_harness.py','tools/verify_player_motion.py','tools/trace_gmf.py','tools/dol.py']
    report={'status':'passed','dol_sha1':dol.sha1,'executable_sha256':sha,'native_game_executable':integrated,
        'gameplay_integration_verified':False,
        'contact_window_cases':windows,'target_invulnerability_cases':invulnerability,'combo_bypass_cases':bypasses,
        'new_animation_reset_cases':resets,'sphere_contact_cases':contacts,'socket_transform_cases':sockets,
        'reaction_reference_cases':references,'reaction_reference_side_cases':sides,
        'original_invulnerable_attempt_consumed_cases':blocked_attempts,'original_single_target_selection_cases':target_selections,
        'max_socket_error':max_error,'unsupported_states_rejected':unsupported,'malformed_cases_rejected':rejected,
        'original':recovered,'source_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
        'scope':'Original normal unarmed Tom/Jerry contact eligibility, inclusive truncated source-frame gates, one-success-per-animation scheduler inhibition, hand bind/socket matrices, body/attack sphere radii, target invulnerability and successful combo bypass/reset. Native game tick ordering, current-other-actor target assignment, floor guard, damage/reaction consumers and rendered game integration require their separate checks.'}
    report_path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'Player combat helper passed; report {report_path}')


if __name__=='__main__':main()
