"""Compare overhead marker placement to original PPC and exercise every PC arena."""
import argparse
import hashlib
import json
import math
import random
import re
import struct
import subprocess
import tempfile
from pathlib import Path
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_PC, UC_PPC_REG_LR, UC_PPC_REG_4
from dol import Dol
from export_player_markers import marker_bytes
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report
from research_player_combat import load_character, IDENTITY
from verify_textures import run, read_png

GLOB, FE, CAMERA, WORLD, NODE, RECORD, OWNER = (0x81300000, 0x81301000, 0x81302000,
                                             0x81303000, 0x81304000, 0x81310000, 0x81380000)


class OriginalMarker:
    def __init__(self, character):
        self.snapshot, self.gcd = load_character(character)
        self.machine, self.cpu = self.snapshot['machine'], self.snapshot['cpu']
        self.machine.functions['marker'] = (0x8003cff8, None)
        self.machine.symbols['marker'] = 0x8003cff8
        self.submissions = []
        def hook(cpu, address, size, user):
            if address == 0x800b8b68:
                self.submissions.append(cpu.reg_read(UC_PPC_REG_4))
                cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        self.cpu.hook_add(UC_HOOK_CODE, hook)
        self.write(0x801a5b44, '>I', GLOB)
        self.write(GLOB+0x518, '>I', FE)
        self.write(GLOB+0x2d878, '>I', CAMERA)
        self.cpu.mem_write(FE+0x5be, b'\1')
        self.cpu.mem_write(OWNER+0xb383, bytes((character,)))
        self.cpu.mem_write(OWNER+0x25d0, self.snapshot['object'])
        self.write(NODE+44, '>f', .000244140625)
        self.character = character
    def write(self, address, form, *values):
        self.cpu.mem_write(address, struct.pack(form, *values))
    def render(self, slot, skin, world, origin, camera, previous=0, smooth=True, visible=True, freeze=False):
        self.cpu.mem_write(RECORD, bytes(0x280))
        self.cpu.mem_write(OWNER+0xb385, bytes((slot,)))
        self.write(RECORD+slot*156, '>I', NODE)
        self.write(RECORD+slot*156+16, '>16f', *IDENTITY)
        self.write(OWNER+0x12a0+6*64, '>16f', *skin)
        self.write(WORLD, '>16f', *world)
        self.write(OWNER+0xb2f4, '>3f', *origin)
        self.write(CAMERA+0x2f8, '>3f', *camera)
        self.write(0x8017eff0+slot*4, '>f', previous)
        self.write(0x8017efec, '>I', int(smooth))
        self.write(0x801a5c00, '>I', int(visible))
        self.write(GLOB+0x500, '>I', 0x100 if freeze else 0)
        self.submissions.clear()
        self.machine.call('marker', RECORD, OWNER, WORLD)
        output = struct.unpack('>16f', self.cpu.mem_read(RECORD+slot*156+16, 64))
        history = struct.unpack('>f', self.cpu.mem_read(0x8017eff0+slot*4, 4))[0]
        return output, history, self.submissions.copy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-exe', type=Path, required=True)
    args = parser.parse_args()
    report = ROOT/'build/pc/player-markers-verification.json'
    begin_report(report)
    native, _, sha = validate_native_build(args.native_exe)
    assets = ROOT/'game/assets/files'
    installed = assets/'GFX/HAUNTED/player_markers.bin'
    expected, recovered = marker_bytes()
    if installed.read_bytes() != expected:
        raise AssertionError('Installed markers differ from original parser, tint, joints or constants')
    process = subprocess.Popen([str(native), '--serve-player-markers'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, text=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    maximum, cases, gates = 0, 0, 0
    rng = random.Random(0x3cff8)
    try:
        for character in (0, 1):
            original = OriginalMarker(character)
            anchor = recovered['characters'][character]
            bank = original.gcd.with_suffix('.wcb').read_bytes()
            count = struct.unpack_from('>I', bank, 28)[0]
            for clip in range(count):
                animation, _, frames, samples, offset = struct.unpack_from('>5I', bank, 40+clip*20)
                for sample in sorted({0, samples//2, samples-1}):
                    skin = struct.unpack_from('>16f', bank, offset+sample*44*64+6*64)
                    yaw = rng.uniform(-math.pi, math.pi)
                    c, s = math.cos(yaw), math.sin(yaw)
                    x, y, z = (rng.uniform(-100,100) for _ in range(3))
                    world = (c,0,-s,0, 0,1,0,0, s,0,c,0, x,y,z,1)
                    world = struct.unpack('>16f', struct.pack('>16f', *world))
                    origin = world[12:15]
                    camera = tuple(rng.uniform(-300,300) for _ in range(3)) if cases%7 else origin
                    previous = 0 if cases%3==0 else rng.uniform(-100,100)
                    smooth = cases%5!=0
                    slot = cases%4
                    wanted, wanted_history, submissions = original.render(slot, skin, world, origin, camera, previous, smooth)
                    if submissions != [RECORD+slot*156]:
                        raise AssertionError('Original did not submit selected numbered mesh')
                    values = [*anchor['bind'], anchor['offset'], *skin, *world, *origin, *camera, previous, int(smooth)]
                    process.stdin.write(' '.join(format(v,'.9g') for v in values)+'\n')
                    process.stdin.flush()
                    actual = [float(v) for v in process.stdout.readline().split()]
                    if len(actual) != 17:
                        raise AssertionError('Native marker helper ended early')
                    delta = max(abs(a-b) for a,b in zip(actual, [*wanted,wanted_history]))
                    maximum = max(maximum, delta)
                    if delta > .00004:
                        raise AssertionError(f'Original placement differs: {character,animation,sample,delta}')
                    cases += 1
            for visible, freeze in ((False,False),(True,True)):
                out, history, draws = original.render(0, IDENTITY, IDENTITY, (0,0,0), (10,10,10), 15, True, visible, freeze)
                if tuple(out)!=IDENTITY or history!=15 or draws:
                    raise AssertionError('Original disabled/uninitialized frozen marker changed')
                gates += 1
    finally:
        process.stdin.close()
        code = process.wait(timeout=10)
        if code:
            raise RuntimeError(process.stderr.read())
    captures = []
    for arena in range(13):
        image = ROOT/'build/research'/f'player-markers-arena-{arena}.png'
        text = run(native, '--player-markers-test', assets, arena, image)
        if not re.search(r'Original player marker integration passed: 13 checks;', text):
            raise AssertionError(text)
        if read_png(image)[:2] != (1280,656):
            raise AssertionError('Missing native composite')
        captures.append(dict(arena=arena, screenshot_sha256=hashlib.sha256(image.read_bytes()).hexdigest()))
    # Corruption must fail through the real arena loader without altering assets.
    rejected = []
    with tempfile.TemporaryDirectory(prefix='wotw-markers-') as temporary:
        root = Path(temporary)
        folder = root/'GFX/HAUNTED'
        folder.mkdir(parents=True)
        # Isolated loader command avoids duplicating the large character banks.
        source = (assets/'GFX/HAUNTED/SHADOW.gmf').read_bytes()
        (folder/'SHADOW.gmf').write_bytes(source)
        for label, offset, raw in [('size',4,struct.pack('>I',1)), ('source_crc',12,bytes(4)),
                                  ('count',16,struct.pack('>I',999999)), ('joint',32,struct.pack('>I',44)),
                                  ('bind_nan',36,bytes.fromhex('7fc00000')), ('scale',72,bytes(4)),
                                  ('texture_range',88+16,struct.pack('>I',0xffffffff)),
                                  ('mesh',248,struct.pack('>I',4)), ('texture',252,struct.pack('>I',4))]:
            broken = bytearray(expected)
            broken[offset:offset+len(raw)] = raw
            (folder/'player_markers.bin').write_bytes(broken)
            run(native,'--player-markers-info',root,expected_code=64)
            rejected.append(label)
        (folder/'player_markers.bin').write_bytes(expected)
        run(native,'--player-markers-info',root)
        (folder/'SHADOW.gmf').write_bytes(source[:-1])
        run(native,'--player-markers-info',root,expected_code=64)
        rejected.append('truncated source')
    paths = ['GFX/HAUNTED/SHADOW.gmf','GFX/HAUNTED/player_markers.bin']
    for relative in ('TOM/tom','JERRY/JERRY'):
        paths.extend(f'GFX/CAST/{relative}.{suffix}' for suffix in ('GCD','wcb'))
    sources = ['port/player_markers.cpp','port/player_markers.h','port/kitchen_map.cpp','port/kitchen_map.h',
               'port/frontend.cpp','port/quick_screen.cpp','port/quick_screen.h','port/core_host.cpp',
               'tools/export_player_markers.py','tools/verify_player_markers.py','tools/build_pc_core.py']
    result = dict(status='passed', executable_sha256=sha, dol_sha1=Dol(ROOT/'baserom.dol').sha1,
                  original_placement_cases=cases, original_disabled_gates=gates, maximum_absolute_difference=maximum,
                  arena_checks=13*13, captures=captures, rejected_cases=rejected,
                  source_sha256={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
                  assets={p:hashlib.sha256((assets/p).read_bytes()).hexdigest() for p in paths},
                  scope='Original HA1P..HA4P geometry, source tint and joint anchors; two preview actors render slots1/2. '
                        'Native placement compared with the full original marker routine at first/middle/last poses '
                        'of all 180 installed clips, camera fallback, smoothing and all four marker slots. '
                        'PC camera/software raster and once-per-changed-pose smoothing cadence remain adaptations. '
                        'No additional fighters, round timer, scores or original full render pipeline claim.')
    report.write_text(json.dumps(result,indent=2)+'\n')
    print(f'Player markers verified: {cases} original placements, {13*13} arena checks, {len(rejected)} rejected assets.')
    print(report)


if __name__ == '__main__':
    main()
