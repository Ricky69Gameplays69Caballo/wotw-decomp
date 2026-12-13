"""Compare normal unarmed jump motor/gravity with executed original PPC blocks."""
import argparse
import hashlib
import json
import random
import re
import struct
import tempfile
from pathlib import Path
from unicorn.ppc_const import UC_PPC_REG_31
from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT, PowerPCMachine, begin_report
from verify_player_motion import ANIM, OWNER, TABLE, bounded, f32, initialize_states, reset_registers
from verify_textures import run, read_png


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-exe', type=Path, required=True)
    args = parser.parse_args()
    path = ROOT / 'build/pc/player-jump-verification.json'
    begin_report(path)
    native, _, sha = validate_native_build(args.native_exe)
    if 'self-test passed' not in run(native):
        raise AssertionError('Launching without command arguments did not reach the native self-test')
    dol = Dol(ROOT / 'baserom.dol')
    machine = PowerPCMachine(dol, {'state': (0x800394bc, 'gpr'),
                                 'gravity_init': (0x800302d4, None),
                                 'gravity': (0x800431a0, None)})
    cpu = machine.cpu
    initialize_states(cpu)
    cpu.mem_write(0x800fc960, struct.pack('>I', 60))
    machine.call('gravity_init', 1, 65535)
    if struct.unpack('>f', cpu.mem_read(0x801a5c20, 4))[0] != f32(-.3):
        raise AssertionError('Original 60 Hz gravity changed')
    glob, frontend = 0x81200000, 0x812f0000
    cpu.mem_write(0x801a5b44, struct.pack('>I', glob))
    cpu.mem_write(glob + 0x518, struct.pack('>I', frontend))
    cpu.mem_write(frontend + 0x5bd, b'\0')
    bindings = {}
    for state, clip, next_state in ((12, 20, 14), (14, 25, 14), (15, 28, 9)):
        record = bytes(cpu.mem_read(TABLE + state*14, 14))
        if (record[9], record[8]) != (clip, next_state):
            raise AssertionError('Original jump animation binding changed')
        start = struct.unpack_from('>H', record, 6)[0]
        rows = bytes(cpu.mem_read(0x8017f53e + start*6, record[4]*6))
        bindings[state] = {'clip': clip, 'next': next_state,
                           'rows': [list(rows[i:i+6]) for i in range(0, len(rows), 6) if rows[i] in (2, 25)]}
    transitions = 0
    for state in (7, 8, 9, 10, 15):
        for motion in (0, 1<<21, 1<<22, 1<<23):
            cpu.mem_write(ANIM + 0x7e04, bytes((state,)))
            if machine.call('state', ANIM, 0, 0, motion | 4, 255) != 12:
                raise AssertionError('Original ground jump does not have expected input priority')
            transitions += 1
    for state in (12, 14):
        for frame in (0, .5, 1.5, 2, 10):
            cpu.mem_write(ANIM + 0x7e04, bytes((state,)))
            cpu.mem_write(ANIM + 0x7dec, struct.pack('>f', frame))
            expected = 15 if state == 14 or frame >= 2 else 255
            if machine.call('state', ANIM, 0, 0, 1<<25, 255) != expected:
                raise AssertionError('Original jump landing predicate differs')
            transitions += 1

    def original(state, motor, gravity, ticks):
        cpu.mem_write(OWNER + 0x8740, bytes((state,)))
        cpu.mem_write(OWNER + 0x87ad, b'\0')  # Normal unarmed variant
        cpu.mem_write(OWNER + 0xb383, b'\0')  # Tom; Jerry follows same path
        cpu.mem_write(OWNER + 0xb3f0, bytes((ticks,)))
        cpu.mem_write(OWNER + 0xb31c, struct.pack('>f', motor))
        cpu.mem_write(OWNER + 0xb310, struct.pack('>f', gravity))
        cpu.mem_write(OWNER + 0xb3c8, bytes(4))  # No temporary gravity override
        cpu.mem_write(OWNER + 0xb3e0, bytes(4))
        reset_registers(cpu)
        cpu.reg_write(UC_PPC_REG_31, OWNER + 0x10000)
        bounded(cpu, 0x80041910, (0x80041950,))
        bounded(cpu, 0x80041c7c, (0x80041d5c,))
        bounded(cpu, 0x80041d5c, (0x80041de0,))
        machine.call('gravity', OWNER)
        v = struct.unpack('>f', cpu.mem_read(OWNER + 0xb31c, 4))[0]
        g = struct.unpack('>f', cpu.mem_read(OWNER + 0xb310, 4))[0]
        counter = cpu.mem_read(OWNER + 0xb3f0, 1)[0]
        return {'motor': v, 'gravity': g, 'ticks': counter, 'delta': f32(v+g)}

    def candidate(state, motor, gravity, ticks):
        return json.loads(run(native, '--player-jump-case', state, format(motor,'.9g'), format(gravity,'.9g'), ticks))

    cases = 0
    max_error = 0
    def compare(state, motor, gravity, ticks):
        nonlocal cases, max_error
        expected = original(state, motor, gravity, ticks)
        actual = candidate(state, motor, gravity, ticks)
        for key in ('motor', 'gravity', 'delta'):
            max_error = max(max_error, abs(f32(actual[key])-expected[key]))
            if f32(actual[key]) != expected[key]:
                raise AssertionError(f'Jump arithmetic differs ({state}, {motor}, {gravity}, {ticks}): {actual}, {expected}')
        if actual['ticks'] != expected['ticks']:
            raise AssertionError('Original jump thrust counter differs')
        cases += 1
        return expected
    for state in (12, 14):
        for ticks in (0, 3, 8, 9, 10, 31, 254, 255):
            for motor, gravity in ((0, 0), (f32(.1), 0), (f32(.1/.75), 0), (5, -4.9), (-1, -5), (f32(3.65), 0)):
                compare(state, motor, f32(gravity), ticks)
    rng = random.Random(0x4a554d50)
    for _ in range(96):
        compare(rng.choice((12,14)), f32(rng.uniform(-5,5)), f32(rng.uniform(-5,0)), rng.randrange(256))
    motor = gravity = height = peak = 0
    ticks = 0
    for tick in range(1, 32):
        result = compare(12, motor, gravity, ticks)
        motor, gravity, ticks = result['motor'], result['gravity'], result['ticks']
        height = f32(height + result['delta'])
        peak = max(peak,height)
    if height >= 0 or abs(peak-20.163734436035156) > .000001:
        raise AssertionError('Flat-floor integration trajectory changed')

    root = ROOT / 'game/assets/files'
    output = run(native, '--player-jump-test', root)
    match = re.search(r'checks passed: (\d+)',output)
    if not match or int(match.group(1)) < 216:
        raise AssertionError('Native jump integration checks did not finish')
    windows = {}
    for command in ('--player-jump-window-test', '--player-jerry-jump-window-test', '--quick-jump-window-test'):
        png = ROOT / 'build/research' / (command[2:]+'.png')
        windows[command] = run(native,command,root,png).strip()
        if ('jump dispatch' not in windows[command] and 'jump routing' not in windows[command]) or read_png(png)[:2] != (1180,650):
            raise AssertionError('Native Space jump window test did not finish')
    rejected = 0
    valid = ['12', '0', '0', '0']
    for i, bad in ((0,'9'),(0,'28'),(0,'-1'),(1,'nan'),(1,'inf'),(1,'101'),(2,'nan'),(2,'-101'),(3,'-1'),(3,'256'),(3,'1x')):
        values = valid.copy();values[i] = bad
        run(native,'--player-jump-case',*values,expected_code=25);rejected += 1
    run(native,'--player-jump-case',expected_code=25);rejected += 1
    with tempfile.TemporaryDirectory(prefix='wotw-jump-') as folder:
        for bad in ('-1,0','2,0','0,nan','0,-1','0,3.01','0,1,7'):
            run(native,'--export-player-jump',root,bad,Path(folder)/'bad.png',expected_code=25);rejected += 1
    sources = ['tools/verify_player_jump.py','tools/verify_player_motion.py','tools/ppc_harness.py',
               'port/player_motion.cpp','port/player_motion.h','port/kitchen_map.cpp','port/kitchen_map.h',
               'port/texture_window.cpp','port/core_host.cpp','port/frontend.cpp','port/quick_screen.cpp']
    assets = ['GFX/KITCHEN/kitchen_map.bin','GFX/KITCHEN/KITCHEN.gmf','GFX/KITCHEN/healthy.gmf']
    assets += ['GFX/CAST/'+p+s for p in ('TOM/tom','JERRY/JERRY') for s in ('.GCD','.wcm','.wca','.wcb')]
    report = {'status':'passed','dol_sha1':dol.sha1,'executable_sha256':sha,
              'bindings':bindings,'transition_cases':transitions,'vertical_cases':cases,'max_vertical_error':max_error,
              'flat_floor_peak':peak,'flat_floor_contact_tick':31,'control_checks':int(match.group(1)),
              'window_verified':True,'windows':windows,'malformed_cases_rejected':rejected,
              'source_sha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
              'assets':{p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in assets},
              'scope':'Normal unarmed jump thrust, damping, gravity gate/vector and state/clip bindings verified against original PPC code; native Space edge input, airborne movement, flat-floor landing, pose translation and Win32/Quick Game routing. Second jump and belly flop are covered separately by verify_player_belly.py. Full original collision, elevated platforms, carried-object variants and damage/combat/AI mechanics remain pending.'}
    path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'Player jump passed: {transitions} original transitions, {cases} original vertical cases (max error {max_error}), {match.group(1)} native integration checks, three Win32 routes.')


if __name__ == '__main__':
    main()
