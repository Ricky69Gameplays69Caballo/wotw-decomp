"""Verify imported original maps, current character/HUD integration and Quick Game switching."""
import argparse
import hashlib
import json
import os
import struct
import tempfile
import zlib
from pathlib import Path
from dol import Dol
from export_arenas import ARENAS, arena_bytes
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report
from trace_battle_hud import HudTrace
from verify_textures import run, read_png


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-exe',type=Path,required=True)
    args=parser.parse_args()
    output=ROOT/'build/pc/all-arenas-verification.json';begin_report(output)
    native,_,sha=validate_native_build(args.native_exe)
    root=ROOT/'game/assets/files';dol=Dol(ROOT/'baserom.dol')
    results=[];assets={};rejected=[]
    def bind(path):
        assets[path.relative_to(root).as_posix()]=digest(path)
    def original_string(address):
        value=bytearray()
        while address and len(value)<128:
            byte=dol.read(address,1)[0]
            if not byte:return value.decode('ascii')
            value.append(byte);address+=1
        raise AssertionError('Invalid original environment string')
    for arena in ARENAS:
        folder=root/'GFX'/arena['folder'];code=arena['code']
        # Confirm that the registry's files belong to this original arena ID.
        record=struct.unpack('>I',dol.read(0x801752d4+arena['id']*4,4))[0]
        pointers=struct.unpack('>8I',dol.read(record,32))
        expected=f"GFX\\{arena['folder']}\\{Path(arena['main']).stem}.PS2".upper()
        if original_string(pointers[0]).upper()!=expected:
            raise AssertionError(f'{code}: original environment table differs')
        if arena['healthy']:
            expected=f"GFX\\{arena['folder']}\\{Path(arena['healthy']).stem}.PS2".upper()
            if original_string(pointers[2]).upper()!=expected:
                raise AssertionError(f'{code}: original healthy-state table differs')
        data,original=arena_bytes(arena)
        if data!=(folder/arena['map_bin']).read_bytes():
            raise AssertionError(f'{code}: installed export differs from fresh original reader/geometry recovery')
        info=json.loads(run(native,'--arena-info',root,code))
        nt,nm,tris=struct.unpack_from('>3I',data,24)
        if (nm,tris,len(info['textures']))!=(info['meshes'],info['triangles'],nt):
            raise AssertionError(f'{code}: native metadata differs')
        # All standalone launcher arguments must resolve, including Beach/ISLAND.
        alias={'ISLAND':'Beach','WILDWEST':'WildWest'}.get(arena['folder'],arena['folder'].title())
        if json.loads(run(native,'--arena-info',root,alias))!=info:
            raise AssertionError('Standalone launcher alias differs')
        controls=run(native,'--arena-controls-test',root,code).strip()
        if 'integration checks passed: 24' not in controls:
            raise AssertionError(f'{code}: current movement/attacks/HUD did not pass')
        png=ROOT/f'build/research/verify-{code}.png'
        run(native,'--export-arena-map',root,code,png)
        w,h,rgba=read_png(png)
        if (w,h)!=(1280,656) or len(set(rgba[0::4]))<64:
            raise AssertionError(f'{code}: empty/invalid native scene')
        # Prove that each map uses its own original OSD container and templates.
        hud_name='battle_hud.bin' if arena['id']==0 else f"battle_hud_{arena['osd']}.bin"
        hud=root/'GFX/OSD'/hud_name;blob=hud.read_bytes()
        containers=[root/'GFX/OSD'/f'{name}.gmf' for name in ('OSD',arena['osd'])]
        for c,path in enumerate(containers):
            source=path.read_bytes()
            if struct.unpack_from('>2I',blob,8+c*8)!=(len(source),zlib.crc32(source)):
                raise AssertionError('Map HUD source binding differs')
            bind(path)
        trace=HudTrace(arena['osd']);at=52
        for slot in range(4):
            for character in (0,1):
                for draw in trace.render(slot,character,health=0,meter=0):
                    record=struct.pack('>4sI4f4I4I',draw['label'].encode(),int(draw['container']!='OSD'),
                                       *draw['xy'],*draw['color'],*(draw['crop'] or [0xffffffff]*4))
                    if blob[at:at+56]!=record:raise AssertionError(f'{code}: original HUD template differs')
                    at+=56
        bind(hud)
        for name in (arena['main'],arena['healthy'],arena['map_bin']):
            if name:bind(folder/name)
        # Place mutations at the actual paths consumed by the native loader,
        # with valid source files present, so failures exercise their guards.
        with tempfile.TemporaryDirectory(prefix=f'wotw-{code}-bad-') as temporary:
            fixture=Path(temporary)/'GFX'/arena['folder'];fixture.mkdir(parents=True)
            for name in (arena['main'],arena['healthy']):
                if name:os.link(folder/name,fixture/name)
            mutations=[('truncated',data[:-1]),('trailing',data+b'\0')]
            first=36+nt*44
            for name,offset,value in [('magic',0,0),('source_crc',12,0),('mesh_count',28,nm+1),
                                      ('texture_source',36,2),('texture_dimensions',40,3),('texture_offset',56,0xffffffff),
                                      ('triangle_mesh',first,nm),('triangle_texture',first+4,nt),
                                      ('vertex_nan',first+12,0x7fc00000),('vertex_range',first+12,0x46c35000)]:
                bad=bytearray(data);struct.pack_into('>I',bad,offset,value);mutations.append((name,bad))
            if not arena['healthy']:
                bad=bytearray(data);struct.pack_into('>I',bad,16,1);mutations.append(('unexpected_secondary',bad))
            for name,bad in mutations:
                (fixture/arena['map_bin']).write_bytes(bad)
                run(native,'--arena-info',temporary,code,expected_code=57)
                rejected.append(f'{code}:{name}')
        results.append(dict(id=arena['id'],code=code,meshes=nm,textures=nt,triangles=tris,
                            source_sha256=original['source_sha256'],render=png.relative_to(ROOT).as_posix(),
                            render_sha256=digest(png),controls=controls,hud_container=arena['osd']))
        print(f'{code}: original export, {nm} meshes/{tris} triangles, 24 current controls/HUD checks, launcher and render passed',flush=True)
    for bad in ('13','-1','+0','','99999999999999999999','unknown'):
        run(native,'--arena-info',root,bad,expected_code=25);rejected.append(f'argument:{bad}')
    quick=run(native,'--quick-game-test',root,ROOT/'build/research/maps-quick-entry.png')
    if 'All 13 Quick Game arena entries' not in quick:raise AssertionError('All-arena Quick entry did not finish')
    win=run(native,'--quick-arenas-window-test',root,ROOT/'build/research/maps-quick-window.png')
    if 'Battle HUD Win32 toggle' not in win or 'Buffered repaint/resize' not in win:
        raise AssertionError('Real U/select/back/HUD Win32 route failed')
    windows={}
    for code in ('BH','BX','HH'):
        windows[code]=run(native,'--arena-window-test',root,code,ROOT/f'build/research/maps-window-{code}.png').strip()
    for sub in ('TOM/tom','JERRY/JERRY'):
        for extension in ('.GCD','.wcm','.wca','.wcb'):bind(root/'GFX/CAST'/(sub+extension))
    for file in (root/'GFX/FE').glob('*'):
        if file.suffix.lower() in ('.gmf','.bin'):bind(file)
    for file in (root/'GFX/SFX').glob('font*'):bind(file)
    sources=['tools/verify_all_arenas.py','tools/export_arenas.py','tools/gmf_scene.py','tools/trace_gmf.py',
             'tools/trace_battle_hud.py','tools/export_battle_hud.py','tools/dol.py','tools/ppc_harness.py',
             'port/arena_descriptors.cpp','port/arena_descriptors.h','port/kitchen_map.cpp','port/kitchen_map.h',
             'port/quick_screen.cpp','port/quick_screen.h','port/frontend.cpp','port/texture_window.cpp',
             'port/battle_hud.cpp','port/battle_hud.h','tools/run_pc_preview.ps1']
    report=dict(status='passed',dol_sha1=dol.sha1,executable_sha256=sha,arenas_verified=13,arenas=results,
                integration_checks=13*24,rejected=rejected,quick_game=quick.strip(),quick_window=win.strip(),
                representative_windows=windows,assets=assets,
                source_sha256={s:digest(ROOT/s) for s in sources},
                scope='All 13 original static arenas and initial healthy pieces; temporary cameras/spawns, '
                      'projected floor boundaries and fixed-height contact. Current Tom/Jerry controls and original HUD. '
                      'Full original collision/terrain following, hazards, water/material passes, destructible states, '
                      'scenery animation, match rules, damage and other roster actors remain unfinished.')
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(f'All 13 arenas passed; {13*24} integration checks; {len(rejected)} invalid cases rejected. {output}')


if __name__=='__main__':main()
