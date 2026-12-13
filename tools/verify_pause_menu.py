"""Verify the PC pause adapter against real assets and its native state tests.

This is functional/pixel verification of new PC composition. It is not a
differential claim about the original pause state machine or menu layout.
"""
import argparse
import hashlib
import json
import re
import shutil
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path
from native_pc import ROOT, validate_native_build


ASSETS = ('GFX/SFX/font_metrics.bin', 'GFX/SFX/FONT.gmf',
          'GFX/FE/BG1.gmf', 'GFX/OSD/OSD.gmf')
SOURCES = ('port/pause_menu.cpp', 'port/pause_menu.h', 'tools/verify_pause_menu.py')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(executable, *args, expected=0):
    result = subprocess.run([str(executable), *map(str, args)], capture_output=True, text=True,
                            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), timeout=45)
    if result.returncode != expected:
        raise AssertionError(f'{args}: exit {result.returncode}, expected {expected}\n{result.stdout}\n{result.stderr}')
    return result.stdout, result.stderr


def png(path):
    """Read the native writer's RGBA PNG and check chunks/stream/filter bytes."""
    data = path.read_bytes()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise AssertionError('Invalid PNG signature')
    at = 8
    compressed = bytearray()
    width = height = 0
    ended = False
    while at < len(data):
        if at+12 > len(data):
            raise AssertionError('Truncated PNG chunk')
        length = struct.unpack_from('>I', data, at)[0]
        kind = data[at+4:at+8]
        body = data[at+8:at+8+length]
        if len(body) != length or at+12+length > len(data):
            raise AssertionError('Invalid PNG chunk size')
        if struct.unpack_from('>I', data, at+8+length)[0] != zlib.crc32(kind+body):
            raise AssertionError('Invalid PNG chunk CRC')
        if kind == b'IHDR':
            width, height, depth, color, compression, filtering, interlace = struct.unpack('>2I5B', body)
            if (depth, color, compression, filtering, interlace) != (8, 6, 0, 0, 0):
                raise AssertionError('Unexpected native PNG format')
        elif kind == b'IDAT':
            compressed.extend(body)
        elif kind == b'IEND':
            ended = True
        at += length+12
    if not ended or (width, height) != (1280, 656):
        raise AssertionError('Incomplete pause screenshot or incorrect dimensions')
    stream = zlib.decompress(compressed)
    stride = width*4+1
    if len(stream) != stride*height or any(stream[y*stride] for y in range(height)):
        raise AssertionError('Unexpected native PNG row/filter')
    rgba = b''.join(stream[y*stride+1:(y+1)*stride] for y in range(height))
    if any(alpha != 255 for alpha in rgba[3::4]):
        raise AssertionError('Pause output must be opaque')
    return rgba


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    native = parser.add_mutually_exclusive_group(required=True)
    native.add_argument('--native-exe', type=Path)
    native.add_argument('--module-exe', type=Path,
                        help='Explicit isolated helper; report is separate and makes no complete-build claim')
    args = parser.parse_args()
    if args.native_exe:
        executable, _, executable_sha = validate_native_build(args.native_exe)
        report_path = ROOT/'build/pc/pause-menu-verification.json'
        kind = 'native_build'
    else:
        executable = args.module_exe.resolve(strict=True)
        executable_sha = sha(executable)
        report_path = ROOT/'build/research/pause/verification.json'
        kind = 'isolated_module'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps({'status': 'running', 'kind': kind}, indent=2)+'\n', encoding='utf-8')
    assets = ROOT/'game/assets/files'
    before = {name: sha(assets/name) for name in ASSETS}
    output, _ = run(executable, '--pause-menu-test', assets)
    match = re.search(r'Pause menu checks passed: (\d+);', output)
    if not match or int(match[1]) < 70:
        raise AssertionError('Native pause state/composition checks did not complete')
    rejected = []
    snapshots = []
    with tempfile.TemporaryDirectory(prefix='wotw-pause-') as folder:
        temp = Path(folder)
        for args_ in ((), ('--pause-menu-test',), ('--pause-menu-test', assets, 'extra'),
                      ('--export-pause-menu', assets, '3', '1', temp/'invalid.png'),
                      ('--export-pause-menu', assets, '0', '2', temp/'invalid.png'),
                      ('--export-pause-menu', assets, '-1', '1', temp/'invalid.png'),
                      ('--export-pause-menu', assets, '4294967296', '1', temp/'invalid.png'),
                      ('--export-pause-menu', assets, 'x', '1', temp/'invalid.png'),
                      ('--export-pause-menu', assets, '0', '1', temp/'invalid.png', 'extra')):
            # The complete executable has a welcome banner with no arguments.
            # All pause-prefixed argument errors must still be strict.
            if not args_ and kind == 'native_build':
                continue
            run(executable, *args_, expected=25)
            rejected.append({'case': 'CLI', 'arguments': list(map(str, args_))})
        rows = {}
        for picker in (0, 1):
            for row in range(3):
                image = temp/f'menu-{picker}-{row}.png'
                run(executable, '--export-pause-menu', assets, row, picker, image)
                rgba = png(image)
                # Exact alpha composition at a corner outside the panel.
                x, y = 1250, 640
                original = ((x*173//1280+y*13//656) % 256,
                            55+y*153//656, 90+x*105//1280)
                expected = bytes((v*105+127)//255 for v in original)+b'\xff'
                at = (y*1280+x)*4
                if rgba[at:at+4] != expected:
                    raise AssertionError('Background dim does not preserve original frame with expected alpha')
                repeated = temp/'repeat.png'
                run(executable, '--export-pause-menu', assets, row, picker, repeated)
                if image.read_bytes() != repeated.read_bytes():
                    raise AssertionError('Repeated pause composition changed without input/time')
                rows[picker, row] = rgba
                snapshots.append({'picker': picker, 'row': row, 'rgba_sha256': hashlib.sha256(rgba).hexdigest()})
        for picker in (0, 1):
            if len({hashlib.sha256(rows[picker, row]).hexdigest() for row in range(3)}) != 3:
                raise AssertionError('Selection highlight does not distinguish all menu rows')
        if rows[0, 2] == rows[1, 2]:
            raise AssertionError('Standalone/picker exit wording did not change')

        # Disposable copies only: corrupt fixtures never change installed assets.
        fixture = temp/'assets'
        for name in ASSETS:
            dest = fixture/name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(assets/name, dest)
        run(executable, '--export-pause-menu', fixture, 0, 1, temp/'fixture.png')
        for name in ASSETS:
            target = fixture/name
            original = target.read_bytes()
            target.unlink()
            run(executable, '--export-pause-menu', fixture, 0, 1, temp/'bad.png', expected=61)
            rejected.append({'case': 'missing asset', 'asset': name})
            target.write_bytes(original[:24])
            run(executable, '--export-pause-menu', fixture, 0, 1, temp/'bad.png', expected=61)
            rejected.append({'case': 'truncated asset', 'asset': name})
            target.write_bytes(original)
        target = fixture/'GFX/OSD/OSD.gmf'
        original = target.read_bytes()
        if original.count(b'PAU1') != 1:
            raise AssertionError('Unexpected original PAU1 shader-name count')
        target.write_bytes(original.replace(b'PAU1', b'NOPE'))
        _, error = run(executable, '--export-pause-menu', fixture, 0, 1, temp/'bad.png', expected=61)
        if 'PAU1' not in error:
            raise AssertionError('Missing pause logo was not identified by name')
        rejected.append({'case': 'missing PAU1 texture label', 'asset': 'GFX/OSD/OSD.gmf'})
    if before != {name: sha(assets/name) for name in ASSETS}:
        raise AssertionError('Installed assets changed during disposable-fixture checks')
    report = {'status': 'passed', 'kind': kind, 'executable_sha256': executable_sha,
              'native_checks': int(match[1]), 'screenshots': snapshots, 'rejected_cases': rejected,
              'source_sha256': {name: sha(ROOT/name) for name in SOURCES}, 'asset_sha256': before,
              'scope': 'PC pause adapter: original font metrics/atlases and blue PAU1 logo, deterministic alpha overlay, immutable world/HUD source, navigation wrap, gameplay-key consumption, atomic resource errors and Resume/Restart/Leave dispatch. Native self-test validates repeated Enter after close cannot dispatch twice. Complete original pause state machine/layout and controller support are not claimed. Integrated actor/reset/picker/window routing is separately exercised by the kitchen/Quick Game tests.'}
    report_path.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(f'Pause menu verified: {match[1]} native checks, {len(snapshots)} deterministic screenshots, {len(rejected)} rejected cases.')
    print(report_path)


if __name__ == '__main__':
    main()
