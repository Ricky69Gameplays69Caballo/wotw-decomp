"""Compare second-jump and belly-flop controls/physics with original PPC blocks."""
import argparse
import hashlib
import json
import math
import random
import re
import struct
import tempfile
from pathlib import Path
from unicorn.ppc_const import UC_PPC_REG_23, UC_PPC_REG_24, UC_PPC_REG_29, UC_PPC_REG_30, UC_PPC_REG_31
from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT, PowerPCMachine, begin_report
from verify_player_motion import ANIM, OWNER, TABLE, bounded, f32, initialize_states, reset_registers
from verify_textures import run, read_png


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-exe', type=Path, required=True)
    args = parser.parse_args()
    path = ROOT / 'build/pc/player-belly-verification.json'
    begin_report(path)
    native, _, sha = validate_native_build(args.native_exe)
    root = ROOT / 'game/assets/files'
    dol = Dol(ROOT / 'baserom.dol')
    machine = PowerPCMachine(dol, {'state': (0x800394bc, 'gpr'),
                                 'gravity_init': (0x800302d4, None),
                                 'gravity': (0x800431a0, None)})
    cpu = machine.cpu
    initialize_states(cpu)
    cpu.mem_write(0x800fc960, struct.pack('>I', 60))
    machine.call('gravity_init', 1, 65535)
    glob, frontend = 0x81200000, 0x812f0000
    cpu.mem_write(0x801a5b44, struct.pack('>I', glob))
    cpu.mem_write(glob + 0x518, struct.pack('>I', frontend))
    cpu.mem_write(frontend + 0x5bd, b'\0')
    bindings = {}
    for state, clip, next_state in ((12,20,14), (13,23,14), (14,25,14), (29,46,14), (71,88,9)):
        record = bytes(cpu.mem_read(TABLE + state*14, 14))
        if (record[9], record[8]) != (clip, next_state):
            raise AssertionError('Original air-action binding changed')
        start = struct.unpack_from('>H', record, 6)[0]
        rows = bytes(cpu.mem_read(0x8017f53e + start*6, record[4]*6))
        bindings[state] = {'clip': clip, 'next': next_state,
                           'rows': [list(rows[i:i+6]) for i in range(0, len(rows), 6) if rows[i] in (2,4,25,34)]}

    def candidate(state, frame=0, frames=20, ticks=0):
        return json.loads(run(native, '--player-air-action-case', state, format(frame,'.9g'), frames, ticks))

    transitions = 0
    # Bit 34 is the forced second jump, bit 4 the state-table attack action,
    # bit 25 floor contact. This does not emulate the whole hardware B filter.
    for state, bit, target in ((12,34,13), (14,34,13), (13,4,29), (13,25,15),
                               (29,25,71), (12,4,255), (14,4,255), (13,34,255),
                               (29,4,255), (71,2,255), (71,4,255)):
        for frame in (0, .5, 2, 8):
            cpu.mem_write(ANIM + 0x7e04, bytes((state,)))
            cpu.mem_write(ANIM + 0x7dec, struct.pack('>f', frame))
            actual = machine.call('state', ANIM, 0, (1 << bit) >> 32, (1 << bit) & 0xffffffff, 255)
            if actual != target:
                raise AssertionError(f'Original transition differs: {state}, bit {bit}: {actual} != {target}')
            transitions += 1

    latch_cases = 0
    for state in (9,12,13,14,29,71):
        for variant in (0,2):
            for pressed in (False,True):
                reset_registers(cpu)
                cpu.reg_write(UC_PPC_REG_31, ANIM)
                cpu.reg_write(UC_PPC_REG_23, 0)
                cpu.reg_write(UC_PPC_REG_24, 4 if pressed else 0)
                cpu.mem_write(ANIM + 0x834, struct.pack('>I', OWNER))
                cpu.mem_write(ANIM + 0x7e04, bytes((state,)))
                cpu.mem_write(ANIM + 0x7dfc, bytes(4))
                cpu.mem_write(OWNER + 0x87ad, bytes((variant,)))
                bounded(cpu, 0x80038454, (0x80038498,))
                flags = struct.unpack('>I', cpu.mem_read(ANIM + 0x7dfc,4))[0]
                if bool(flags & 0x10000) != (state == 12 and variant != 2 and pressed):
                    raise AssertionError('Original early second-jump latch differs')
                latch_cases += 1

    gate_cases = 0
    for state in (9,12,13,14,29,71):
        for ticks in (0,1,8,9,10,11,31,254,255):
            for queued in (False,True):
                reset_registers(cpu)
                cpu.reg_write(UC_PPC_REG_29, OWNER + 0x10000)
                cpu.reg_write(UC_PPC_REG_30, 0)
                cpu.reg_write(UC_PPC_REG_31, 0)
                cpu.mem_write(OWNER + 0x8740, bytes((state,)))
                cpu.mem_write(OWNER + 0xb3f0, bytes((ticks,)))
                cpu.mem_write(OWNER + 0x8738, struct.pack('>I', 0x10000 if queued else 0))
                bounded(cpu, 0x8003dfd0, (0x8003e00c,))
                actual = candidate(state,ticks=ticks)['double_ready'] and queued
                forced = bool(cpu.reg_read(UC_PPC_REG_30) & 4)
                pending = bool(struct.unpack('>I', cpu.mem_read(OWNER + 0x8738,4))[0] & 0x10000)
                if actual != forced or pending != (queued and not forced):
                    raise AssertionError(f'Second-jump gate differs: {state}, {ticks}, {queued}')
                gate_cases += 1

    windows = 0
    lengths = {}
    for character in json.loads(run(native,'--character-animations',root))['characters']:
        lengths[character['name']] = {str(s): next(c['source_frames'] for c in character['clips'] if c['id']==bindings[s]['clip'])
                                       for s in (13,29,71)}
        frames = lengths[character['name']]['13']
        for half in range(frames*2+2):
            frame = half/2
            reset_registers(cpu)
            cpu.reg_write(UC_PPC_REG_31, ANIM)
            cpu.mem_write(ANIM + 0x7dfa, struct.pack('>H', frames))
            cpu.mem_write(ANIM + 0x1c40, struct.pack('>H', math.floor(frame)))
            cpu.mem_write(ANIM + 0x7e00, bytes(2))
            bounded(cpu, 0x8003affc, (0x8003b048,))
            eligible = bool(struct.unpack('>H', cpu.mem_read(ANIM + 0x7e00,2))[0] & 0x80)
            for state in (12,13,14,29,71):
                actual = candidate(state,frame,frames)
                if actual['belly_ready'] != (state == 13 and eligible):
                    raise AssertionError('Original second-jump air-attack window differs')
                if actual['clip'] != bindings[state]['clip'] or actual['next'] != bindings[state]['next']:
                    raise AssertionError('Native clip/default-state binding differs')
                windows += 1

    def original(character, state, motor, gravity, ticks, frame):
        cpu.mem_write(OWNER + 0x8740, bytes((state,)))
        cpu.mem_write(OWNER + 0x8728, struct.pack('>f',frame))
        cpu.mem_write(OWNER + 0x87ad, b'\0')
        cpu.mem_write(OWNER + 0xb383, bytes((character,)))
        cpu.mem_write(OWNER + 0xb3f0, bytes((ticks,)))
        cpu.mem_write(OWNER + 0xb31c, struct.pack('>f',motor))
        cpu.mem_write(OWNER + 0xb310, struct.pack('>f',gravity))
        cpu.mem_write(OWNER + 0xb3c8, bytes(4))
        cpu.mem_write(OWNER + 0xb3e0, bytes(4))
        reset_registers(cpu)
        cpu.reg_write(UC_PPC_REG_31, OWNER + 0x10000)
        bounded(cpu, 0x80041910, (0x80041950,))
        bounded(cpu, 0x80041c7c, (0x80041d5c,))
        bounded(cpu, 0x80041d5c, (0x80041de0,))
        machine.call('gravity', OWNER)
        v = struct.unpack('>f', cpu.mem_read(OWNER + 0xb31c,4))[0]
        g = struct.unpack('>f', cpu.mem_read(OWNER + 0xb310,4))[0]
        return {'motor':v, 'gravity':g, 'ticks':cpu.mem_read(OWNER+0xb3f0,1)[0], 'delta':f32(v+g)}

    cases = 0
    max_error = 0
    def compare(character, state, motor, gravity, ticks, frame):
        nonlocal cases, max_error
        expected = original(character,state,motor,gravity,ticks,frame)
        actual = json.loads(run(native,'--player-jump-case',state,format(motor,'.9g'),format(gravity,'.9g'),ticks,format(frame,'.9g')))
        for key in ('motor','gravity','delta'):
            error = abs(f32(actual[key])-expected[key])
            max_error = max(max_error,error)
            if f32(actual[key]) != expected[key]:
                raise AssertionError(f'Air-action arithmetic differs: {character}, {state}, {motor}, {gravity}, {ticks}, {frame}: {actual}, {expected}')
        if actual['ticks'] != expected['ticks']:
            raise AssertionError('Air-action thrust byte differs')
        cases += 1
        return expected

    for character in (0,1):
        for state in (13,29):
            for ticks in (0,8,9,10,254,255):
                for frame in (0,2,2.5):
                    for motor, gravity in ((0,0),(0,-5),(f32(.1/.75),f32(-.2)),(5,f32(-4.9)),(-1,-5)):
                        compare(character,state,motor,gravity,ticks,frame)
    rng = random.Random(0x42454c4c)
    for _ in range(96):
        compare(rng.randrange(2),rng.choice((13,29)),f32(rng.uniform(-5,5)),f32(rng.uniform(-5,0)),rng.randrange(256),f32(rng.uniform(0,30)))
    for character in (0,1):
        motor = gravity = 0
        ticks = 0
        for tick in range(1,49):
            state = 13 if tick<=6 else 29
            if tick==7:
                motor=ticks=0 # Original new-animation motor/counter reset
            result = compare(character,state,motor,gravity,ticks,(tick-1)/2 if tick<=6 else (tick-7)/2)
            motor,gravity,ticks = result['motor'],result['gravity'],result['ticks']

    output = run(native,'--player-belly-test',root)
    match = re.search(r'checks passed: (\d+)',output)
    if not match or int(match.group(1)) < 88:
        raise AssertionError('Native belly-flop integration checks did not finish')
    window_results = {}
    for command in ('--player-belly-window-test','--player-jerry-belly-window-test','--quick-belly-window-test'):
        png = ROOT / 'build/research' / (command[2:]+'.png')
        window_results[command] = run(native,command,root,png).strip()
        if 'belly-flop' not in window_results[command] or read_png(png)[:2] != (1180,650):
            raise AssertionError('Native jump/second-jump/B Win32 route failed')
    rejected = 0
    valid = ['13','0','12','10']
    for i,bad in ((0,'28'),(0,'-1'),(0,'+13'),(0,'4294967296'),(1,'nan'),(1,'inf'),(1,'-1'),(1,'513'),(2,'0'),(2,'513'),(3,'256'),(3,'-1'),(3,'1x')):
        values=valid.copy();values[i]=bad
        run(native,'--player-air-action-case',*values,expected_code=25);rejected+=1
    run(native,'--player-air-action-case',expected_code=25);rejected+=1
    for frame in ('nan','-1','513','1x'):
        run(native,'--player-jump-case',29,0,0,0,frame,expected_code=25);rejected+=1
    with tempfile.TemporaryDirectory(prefix='wotw-belly-') as folder:
        for bad in ('-1,0','2,0','0,nan','0,-1','0,3.01','0,1,7'):
            run(native,'--export-player-belly',root,bad,Path(folder)/'bad.png',expected_code=25);rejected+=1
    sources = ['tools/verify_player_belly.py','tools/verify_player_motion.py','tools/ppc_harness.py',
               'port/player_motion.cpp','port/player_motion.h','port/kitchen_map.cpp','port/kitchen_map.h',
               'port/texture_window.cpp','port/gmf_textures.h','port/core_host.cpp','port/frontend.cpp','port/quick_screen.cpp']
    assets = ['GFX/KITCHEN/kitchen_map.bin','GFX/KITCHEN/KITCHEN.gmf','GFX/KITCHEN/healthy.gmf']
    assets += ['GFX/CAST/'+p+s for p in ('TOM/tom','JERRY/JERRY') for s in ('.GCD','.wcm','.wca','.wcb')]
    report = {'status':'passed','dol_sha1':dol.sha1,'executable_sha256':sha,
              'bindings':bindings,'characters':lengths,'transition_cases':transitions,'latch_cases':latch_cases,
              'second_jump_gate_cases':gate_cases,'attack_window_cases':windows,
              'vertical_cases':cases,'max_vertical_error':max_error,'control_checks':int(match.group(1)),
              'window_verified':True,'windows':window_results,'malformed_cases_rejected':rejected,
              'source_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
              'assets':{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in assets},
              'scope':'Original unarmed second-jump latch/gate, state-table attack/contact transitions, air-attack window, second-jump thrust and belly-flop gravity verified by executing original PPC blocks. Native Space/release/Space/B, both original character clips and flat-floor recovery verified through integration and real Win32/Quick Game routes. Full hardware input filtering, original collision/momentum, damage, knockback and combat targets remain pending.'}
    path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'Player belly flop passed: {transitions} transitions, {latch_cases} latches, {gate_cases} second-jump gates, {windows} attack windows, {cases} vertical cases (max error {max_error}), {match.group(1)} integration checks, three Win32 routes.')


if __name__ == '__main__':
    main()
