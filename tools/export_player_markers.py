"""Recover HA1P..HA4P through the original shared GDS parser and tint routine."""
import hashlib
import json
import struct
import zlib
from dol import Dol
from gmf_scene import recover_scene
from ppc_harness import ROOT
from research_player_combat import load_character
from trace_gmf import trace_reader


def marker_bytes():
    dol = Dol(ROOT/'baserom.dol')
    path = ROOT/'game/assets/files/GFX/HAUNTED/SHADOW.gmf'
    snapshot = {}
    trace = trace_reader(path, geometry_dump=snapshot)
    cpu, machine = snapshot['cpu'], snapshot['machine']
    machine.functions['tint'] = (0x800b2124, None)
    machine.symbols['tint'] = 0x800b2124
    geometry = struct.unpack_from('>I', snapshot['object'], 8)[0]
    source_ids, scales = [], []
    for slot in range(4):
        token = ('HA%dP' % (slot+1)).encode()
        matches = [n for n in range(10) if bytes(cpu.mem_read(geometry+n*156+4, 4))[::-1] == token]
        if len(matches) != 1:
            raise ValueError('Missing/duplicate original marker mesh')
        index = matches[0]
        source_ids.append(index)
        record = geometry+index*156
        node = struct.unpack('>I', cpu.mem_read(record, 4))[0]
        scales.append(struct.unpack('>f', cpu.mem_read(node+44, 4))[0])
        rgb = dol.read(0x8017efb4+slot*3, 3)
        machine.call('tint', record, *rgb)
    # Render overwrites the initial instance transform. Export raw GX positions;
    # runtime applies the recovered facing/scale/animated-joint transform.
    def raw_positions(mesh, primitive, array, attrs, values, indices, world):
        return values[9], values
    scene = recover_scene(path, loaded=(trace, snapshot), vertex_transform=raw_positions)
    triangles = [(source_ids.index(m), t, f, v) for m, t, f, v in scene['triangles'] if m in source_ids]
    selected = sorted({t for _, t, _, _ in triangles})
    if len(triangles) != 16 or len(selected) != 4:
        raise ValueError('Unexpected original marker geometry')
    body = bytearray()
    characters = []
    for character in (0, 1):
        joint = dol.read(0x8017d468+character*0xd8+0xc8, 1)[0]
        loaded, gcd = load_character(character)
        joints = struct.unpack_from('>I', loaded['object'], 52)[0]
        bind = struct.unpack('>3f', loaded['cpu'].mem_read(joints+joint*56+4, 12))
        offset = struct.unpack('>f', dol.read(0x8017efc0+character*4, 4))[0]
        shared = struct.unpack('>f', dol.read(0x8017efa0, 4))[0]
        offset = struct.unpack('>f', struct.pack('>f', offset+shared))[0]
        body.extend(struct.pack('>I4f', joint, *bind, offset))
        characters.append(dict(joint=joint, bind=bind, offset=offset, gcd_sha256=hashlib.sha256(gcd.read_bytes()).hexdigest()))
    body.extend(struct.pack('>4f', *scales))
    for n in selected:
        t = scene['textures'][n]
        body.extend(struct.pack('>10I', t['width'], t['height'], t['format'], int(t['mipmaps']),
                                t['data_offset'], 0, 0, 0, t['wrap_s'], t['wrap_t']))
    for mesh, texture, flags, vertices in triangles:
        body.extend(struct.pack('>3I', mesh, selected.index(texture), flags))
        for v in vertices:
            body.extend(struct.pack('>5f4B', *v))
    source = path.read_bytes()
    smoothing = struct.unpack('>I', dol.read(0x8017efec, 4))[0]
    data = struct.pack('>4s7I', b'WPM1', 32+len(body), len(source), zlib.crc32(source), 4, 4, 16, smoothing)+body
    return data, dict(dol_sha1=dol.sha1, source_sha256=hashlib.sha256(source).hexdigest(),
                      characters=characters, meshes=['HA1P','HA2P','HA3P','HA4P'],
                      triangles=16, scales=scales, smoothing=smoothing,
                      rgb=list(dol.read(0x8017efb4, 12)), output_sha256=hashlib.sha256(data).hexdigest())


def main():
    data, report = marker_bytes()
    output = ROOT/'game/assets/files/GFX/HAUNTED/player_markers.bin'
    output.write_bytes(data)
    (ROOT/'build/research/player-marker-export.json').write_text(json.dumps(report, indent=2)+'\n')
    print(f'Exported four original overhead markers: {len(data)} bytes; {output}')


if __name__ == '__main__':
    main()
