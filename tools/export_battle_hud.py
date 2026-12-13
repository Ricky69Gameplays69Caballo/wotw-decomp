"""Export original Quick Game draw templates; runtime remains native C++."""
import hashlib
import json
import struct
import zlib
from trace_battle_hud import HudTrace
from ppc_harness import ROOT

def export_hud(arena_container='KITCHEN'):
    trace=HudTrace(arena_container);records=[]
    for slot in range(4):
        for character in (0,1):
            draws=trace.render(slot,character,health=0,meter=0)
            if len(draws)!=8:raise AssertionError('Expected eight original HUD layers')
            for draw in draws:
                if abs(draw['angle'][0])>1e-7 or draw['angle'][1] not in (0,1):raise AssertionError('Only settled HUD templates supported')
                records.append(struct.pack('>4sI4f4I4I',draw['label'].encode(),int(draw['container']!='OSD'),
                    *draw['xy'],*draw['color'],*(draw['crop'] or [0xffffffff]*4)))
    raw=trace.dol.read(0x80182e08,168)
    health_pad,health_span=struct.unpack_from('>2f',raw,0x28)
    rage_pad,rage_span=struct.unpack_from('>2f',raw,0x58)
    rage_uv=struct.unpack('>f',trace.dol.read(0x800f5650,4))[0]
    filename='battle_hud.bin' if arena_container=='KITCHEN' else f'battle_hud_{arena_container}.bin'
    path=ROOT/'game/assets/files/GFX/OSD'/filename
    containers=[(ROOT/f'game/assets/files/GFX/OSD/{name}.gmf').read_bytes() for name in ('OSD',arena_container)]
    header=struct.pack('>4s7I',b'WHD1',32+20+64*56,len(containers[0]),zlib.crc32(containers[0]),
                       len(containers[1]),zlib.crc32(containers[1]),64,56)
    data=header+struct.pack('>5f',health_pad,health_span,rage_pad,rage_span,rage_uv)+b''.join(records)
    if len(data)!=32+20+64*56:raise AssertionError('HUD export length differs')
    path.write_bytes(data)
    report=dict(status='exported',dol_sha1=trace.dol.sha1,templates=64,bytes=len(data),
        source_sha256={f'GFX/OSD/{name}.gmf':hashlib.sha256(blob).hexdigest() for name,blob in zip(('OSD',arena_container),containers)},
        export_sha256=hashlib.sha256(data).hexdigest(),dynamic=[health_pad,health_span,rage_pad,rage_span,rage_uv])
    report_name='battle-hud-export.json' if arena_container=='KITCHEN' else f'battle-hud-export-{arena_container}.json'
    (ROOT/'build/research'/report_name).write_text(json.dumps(report,indent=2)+'\n')
    print(f'Exported 64 original HUD templates: {path}')

def export_all_huds():
    from export_arenas import ARENAS
    for arena in ARENAS:
        export_hud(arena['osd'])

if __name__=='__main__':export_all_huds()
