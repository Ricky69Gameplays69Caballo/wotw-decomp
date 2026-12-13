"""Compare the native battle HUD with original PPC draws and Dolphin texture pixels."""
import argparse
import hashlib
import json
import os
import struct
import subprocess
import tempfile
from pathlib import Path
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report
from trace_battle_hud import HudTrace
from texture_oracle import build_oracle
from verify_textures import run, read_png


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-exe', type=Path, required=True)
    parser.add_argument('--zig', type=Path, required=True)
    args = parser.parse_args()
    output = ROOT/'build/pc/battle-hud-verification.json'
    begin_report(output)
    native, _, sha = validate_native_build(args.native_exe)
    assets = ROOT/'game/assets/files'
    trace = HudTrace()
    cases = 0
    maximum = 0
    labels = {('OSD', label) for label in ('TO1B','JE1B','TO1P','JE1P')}
    if struct.unpack('>d',trace.dol.read(0x800f5680,8))!=(-.5,):
        raise AssertionError('Original portrait reaction threshold changed')
    # Run complete original Reset/SetUpHeadImages and health/bars/head bodies.
    # Platform shader lookup and draw submissions are intercepted, not their
    # arithmetic. Settled transforms and normal costumes are in scope here.
    states = [(h, 100, m, False, 0, p)
              for h, m in ((0, 0), (1, 1), (25, 25), (50, 50), (99, 99), (100, 100))
              for p in (0, 17, 18, 35)]
    states += [(37, 63, 100, True, ticks, 0) for ticks in (900, 899, 450, 1, 0)]
    for slot in range(4):
        for character in (0, 1):
            for health, display_health, meter, active, ticks, phase in states:
                expected = trace.render(slot, character, health, meter, active, ticks, phase, display_health)
                actual = json.loads(run(native, '--battle-hud-case', assets, slot, character,
                                       health, display_health, meter, int(active), ticks, phase))
                if len(expected) != len(actual):
                    raise AssertionError(f'Layer count differs: {slot, character, health, meter, active, ticks, phase}')
                for source, draw in zip(expected, actual):
                    for key in ('label', 'container', 'color', 'crop'):
                        if source[key] != draw[key]:
                            raise AssertionError(f'Original {key} differs: {source}, {draw}')
                    delta = max(abs(a-b) for a, b in zip(source['xy'], draw['xy']))
                    maximum = max(maximum, delta)
                    if delta > 1.2e-7:
                        raise AssertionError(f'Original HUD coordinates differ: {source}, {draw}')
                    if abs(source['angle'][0]) > 1e-7 or source['angle'][1] not in (0, 1):
                        raise AssertionError('Unexpected original unsettled transform')
                    labels.add((source['container'], source['label']))
                cases += 1

    # Every installed exported template must still be the captured source draw.
    blob = (assets/'GFX/OSD/battle_hud.bin').read_bytes()
    if len(blob) != 3636 or struct.unpack_from('>4s2I', blob) != (b'WHD1', 3636, 880288):
        raise AssertionError('HUD export header changed')
    at = 52
    for slot in range(4):
        for character in (0, 1):
            for draw in trace.render(slot, character, health=0, meter=0):
                record = struct.pack('>4sI4f4I4I', draw['label'].encode(), int(draw['container']=='KITCHEN'),
                                     *draw['xy'], *draw['color'], *(draw['crop'] or [0xffffffff]*4))
                if blob[at:at+56] != record:
                    raise AssertionError('Installed template differs from original PPC')
                at += 56
    dynamic = (*struct.unpack('>2f', trace.dol.read(0x80182e30, 8)),
               *struct.unpack('>2f', trace.dol.read(0x80182e60, 8)),
               *struct.unpack('>f', trace.dol.read(0x800f5650, 4)))
    if struct.unpack_from('>5f', blob, 32) != dynamic:
        raise AssertionError('Installed dynamic constants differ from original DOL')

    reference, reference_info = build_oracle(args.zig)
    oracle = subprocess.Popen([str(reference)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    textures = []
    rejected = []
    try:
        with tempfile.TemporaryDirectory(prefix='wotw-hud-') as folder:
            temp = Path(folder)
            for container in ('OSD', 'KITCHEN'):
                logical = f'GFX/OSD/{container}.PS2'
                source = (assets/f'GFX/OSD/{container}.gmf').read_bytes()
                metadata = json.loads(run(native, '--texture-info', assets, logical))
                catalog = {t['index']:t for t in trace.catalog if t['container']==container}
                if len(metadata) != len(trace.metadata[container]):
                    raise AssertionError('Native HUD container metadata count differs')
                for index, (expected, actual) in enumerate(zip(trace.metadata[container], metadata)):
                    if actual['index'] != index or {k:v for k,v in actual.items() if k!='index'} != expected:
                        raise AssertionError('Native HUD metadata differs from original loader')
                    if index not in catalog:
                        continue
                    entry=catalog[index]
                    if (container, entry['label']) not in labels:
                        continue
                    w, h, fmt = entry['width'], entry['height'], entry['format']
                    count = w*h//2 if fmt==14 else w*h*(4 if fmt==6 else 1)
                    raw = source[entry['data_offset']:entry['data_offset']+count]
                    palette = source[entry['palette_offset']:entry['palette_offset']+entry['palette_entries']*2] if fmt==9 else b''
                    oracle.stdin.write(struct.pack('<5I', w,h,fmt,len(raw),len(palette))+raw+palette)
                    oracle.stdin.flush()
                    rgba = oracle.stdout.read(w*h*4)
                    png = temp/'texture.png'
                    run(native, '--export-texture', assets, logical, entry['index'], png)
                    if len(rgba)!=w*h*4 or read_png(png)!=(w,h,rgba):
                        raise AssertionError('Native HUD texture pixels differ from Dolphin')
                    textures.append(dict(container=container,label=entry['label'],pixels=w*h,
                                         rgba_sha256=hashlib.sha256(rgba).hexdigest()))

            values = ['0','0','100','100','0','0','0','0']
            for index, bad in ((0,'4'),(0,'-1'),(1,'2'),(2,'101'),(2,'nan'),(3,'-1'),
                               (4,'inf'),(5,'2'),(6,'901'),(7,'36'),(7,'+1'),(7,'1x'),(7,'4294967296')):
                bad_values = values.copy();bad_values[index] = bad
                run(native, '--battle-hud-case', assets, *bad_values, expected_code=25)
                rejected.append(f'argument_{index}_{bad}')
            run(native, '--battle-hud-case', assets, expected_code=25)
            rejected.append('missing_arguments')
            fixture = temp/'GFX/OSD';fixture.mkdir(parents=True)
            for name in ('OSD.gmf','KITCHEN.gmf'):
                os.link(assets/'GFX/OSD'/name, fixture/name)
            mutations = [('truncated', blob[:-1]), ('trailing', blob+b'\0')]
            for name, offset, value in (('bad_magic',0,0),('wrong_source_crc',12,0),('bad_container',56,2),
                                        ('nonfinite_coordinate',60,0x7fc00000),('invalid_color',76,129),
                                        ('partial_crop_sentinel',96,0),('out_of_bounds_crop',52+56+48,999)):
                bad = bytearray(blob);struct.pack_into('>I',bad,offset,value);mutations.append((name,bad))
            for name, bad in mutations:
                (fixture/'battle_hud.bin').write_bytes(bad)
                run(native,'--battle-hud-case',temp,*values,expected_code=60)
                rejected.append(name)
    finally:
        oracle.stdin.close()
        if oracle.wait(timeout=5):
            raise AssertionError('Dolphin texture reference failed')

    preview = ROOT/'build/research/battle-hud-default.png'
    integration = run(native,'--battle-hud-test',assets,preview).strip()
    if 'Battle HUD integration checks passed:' not in integration or read_png(preview)[:2]!=(1280,656):
        raise AssertionError('HUD scene integration failed')
    # The real Quick Game route includes WM_TIMER, H dispatch/held-repeat,
    # frozen redraws and 24 resize/repaint cycles with original restored pixels.
    window = ROOT/'build/research/battle-hud-quick-window.png'
    win_output = run(native,'--quick-berserk-window-test',assets,window)
    if 'Battle HUD Win32 toggle' not in win_output or read_png(window)[:2]!=(1180,650):
        raise AssertionError('Quick Game HUD window route failed')
    sources = ['tools/verify_battle_hud.py','tools/trace_battle_hud.py','tools/export_battle_hud.py',
               'tools/trace_gmf.py','tools/ppc_harness.py','tools/verify_player_motion.py',
               'tools/verify_textures.py','tools/texture_oracle.py','tools/native_pc.py',
               'port/battle_hud.cpp','port/battle_hud.h','port/kitchen_map.cpp','port/kitchen_map.h',
               'port/texture_window.cpp','port/frontend.cpp','port/core_host.cpp','tools/build_pc_core.py']
    bound = ['GFX/OSD/OSD.gmf','GFX/OSD/KITCHEN.gmf','GFX/OSD/battle_hud.bin']
    # Integration also depends on the installed map and character pose banks.
    bound += [p.relative_to(assets).as_posix() for p in assets.rglob('*.bin') if 'OSD' not in p.parts]
    bound += [p.relative_to(assets).as_posix() for p in (assets/'GFX/FE').glob('*.gmf')]
    bound += ['GFX/KITCHEN/KITCHEN.gmf','GFX/KITCHEN/healthy.gmf']
    bound += ['GFX/CAST/'+p+s for p in ('TOM/tom','JERRY/JERRY') for s in ('.GCD','.wcm','.wca','.wcb')]
    report = dict(status='passed',dol_sha1=trace.dol.sha1,executable_sha256=sha,draw_cases=cases,
                  maximum_coordinate_error=maximum,texture_pixels=sum(t['pixels'] for t in textures),
                  textures=textures,texture_reference=reference_info,rejected=rejected,
                  integration=integration,quick_game_window=win_output.strip(),
                  source_sha256={s:hashlib.sha256((ROOT/s).read_bytes()).hexdigest() for s in sources},
                  assets={s:hashlib.sha256((assets/s).read_bytes()).hexdigest() for s in sorted(set(bound))},
                  scope='Four original settled slots, normal Tom/Jerry costumes; two real preview actors. '
                        'Original draw arithmetic and decoded pixels, not an original GX rasterization match. '
                        'Live damage/HUD behavior is checked separately by verify_combat_integration.py. '
                        'Roster spawning and ready-bar wobble remain unfinished.')
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','draw_cases','maximum_coordinate_error','texture_pixels','integration')},indent=2))


if __name__=='__main__':
    main()
