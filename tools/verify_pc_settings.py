"""Check preference file validation and real menu Confirm/Cancel persistence."""
import argparse
import hashlib
import json
import struct
import subprocess
import tempfile
import zlib
from pathlib import Path
from native_pc import ROOT, validate_native_build
from ppc_harness import begin_report
from verify_textures import read_png


def run(native, *args, expected=0):
    p = subprocess.run([str(native), *map(str, args)], capture_output=True, text=True,
                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), timeout=60)
    if p.returncode != expected:
        raise AssertionError(f'{args}: {p.returncode} instead of {expected}\n{p.stdout}\n{p.stderr}')
    return p.stdout


def encoded(language=0, music=.8, effects=.8, fight=(90, 3, 1, 1, 1)):
    b = struct.pack('>4s3I2f5I4I', b'WPS1', 1, 64, language, music, effects, *fight, 0, 0, 0, 0)
    return b+struct.pack('>I', zlib.crc32(b))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--native-exe', type=Path, required=True)
    args = p.parse_args()
    output = ROOT/'build/pc/pc-settings-verification.json'
    begin_report(output)
    native, _, executable_sha = validate_native_build(args.native_exe)
    assets = ROOT/'game/assets/files'
    installed = assets.parent/'pc_settings.bin'
    original = installed.read_bytes() if installed.exists() else None
    cases = 0
    rejected = []
    with tempfile.TemporaryDirectory(prefix='wotw-preferences-') as temporary:
        path = Path(temporary)/'preferences.bin'
        if json.loads(run(native, '--pc-settings-info', path))['found']:
            raise AssertionError('Missing preferences not treated as first launch')
        for language in range(6):
            for time in (60, 90, 120, 0xffffffff):
                fight = (time, (1, 3, 5)[language % 3], language % 3, language % 2, (language+1) % 2)
                music, effects = language/5, 1-language/5
                b = encoded(language, music, effects, fight)
                path.write_bytes(b)
                result = json.loads(run(native, '--pc-settings-info', path))
                if (not result['found'] or result['language'] != language or result['fight'] != list(fight) or
                        abs(result['music']-music) > 1e-7 or abs(result['effects']-effects) > 1e-7 or path.read_bytes() != b):
                    raise AssertionError('Valid preferences differ or read mutated file')
                cases += 1
        good = encoded()
        malformed = [('truncated', good[:-1]), ('trailing', good+b'\0'), ('checksum', good[:-1]+bytes([good[-1]^1]))]
        for offset, value, label in ((0, 0, 'magic'), (4, 2, 'version'), (8, 65, 'length'), (12, 6, 'language'),
                                     (16, 0x7fc00000, 'NaN gain'), (16, 0x7f800000, 'infinite gain'),
                                     (16, 0xbf000000, 'negative gain'), (20, 0x40000000, 'excessive gain'),
                                     (24, 0, 'zero time'), (28, 2, 'invalid rounds'), (32, 3, 'difficulty'),
                                     (36, 2, 'rumble'), (40, 2, 'markers'), (44, 1, 'reserved')):
            bad = bytearray(good)
            struct.pack_into('>I', bad, offset, value)
            struct.pack_into('>I', bad, 60, zlib.crc32(bad[:60]))
            malformed.append((label, bytes(bad)))
        for label, b in malformed:
            path.write_bytes(b)
            run(native, '--pc-settings-info', path, expected=63)
            if path.read_bytes() != b:
                raise AssertionError('Invalid preferences were overwritten on read')
            rejected.append(label)
        for arguments in (('--pc-settings-info',), ('--pc-settings-info', path, 'extra')):
            run(native, *arguments, expected=25)
            rejected.append('CLI')
        image = ROOT/'build/research/pc-settings-menu.png'
        text = run(native, '--pc-settings-menu-test', assets, path, image)
        if 'PC preferences menu checks passed: 8;' not in text or read_png(image)[:2] != (640, 480):
            raise AssertionError('Real menu persistence checks did not complete')
        result = json.loads(run(native, '--pc-settings-info', path))
        if result['language'] != 3 or result['fight'] != [90, 1, 0, 0, 0] or abs(result['music']-.5) > 1e-7:
            raise AssertionError('Fresh process did not restore committed menu values')
        if list(path.parent.glob('*.tmp.*')):
            raise AssertionError('Atomic writes left temporary files')
        # A destination directory must fail without damaging its existing contents.
        folder = Path(temporary)/'directory'
        folder.mkdir()
        sentinel = folder/'sentinel.txt'
        sentinel.write_text('keep', encoding='utf-8')
        run(native, '--pc-settings-menu-test', assets, folder, image, expected=63)
        if sentinel.read_text(encoding='utf-8') != 'keep' or list(folder.parent.glob('*.tmp.*')):
            raise AssertionError('Failed atomic replace damaged destination or leaked temporary')
        rejected.append('directory destination')
    if (installed.read_bytes() if installed.exists() else None) != original:
        raise AssertionError('Tests changed the user preference file')
    sources = ['port/pc_settings.cpp', 'port/pc_settings.h', 'port/frontend.cpp', 'port/kitchen_map.cpp',
               'port/core_host.cpp', 'tools/build_pc_core.py', 'tools/verify_pc_settings.py']
    report = dict(status='passed', executable_sha256=executable_sha, valid_files=cases, menu_checks=8,
                  rejected_cases=rejected, live_preferences_untouched=True,
                  source_sha256={s: hashlib.sha256((ROOT/s).read_bytes()).hexdigest() for s in sources},
                  screenshot_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),
                  scope='PC language and confirmed audio/fight preferences; bounded version/checksum/value validation, '
                        'atomic replacement, real preview/Cancel/Confirm and separate-process reload. '
                        'Original memory-card saves, unlocks and campaign progression remain unfinished.')
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(f'PC preferences verified: {cases} valid files, 8 real menu checks, {len(rejected)} rejected cases; live preferences unchanged.')
    print(output)


if __name__ == '__main__':
    main()
