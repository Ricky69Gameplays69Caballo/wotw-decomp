"""Export source-bound original HMG1 music, including its ordered padded cues.

No external decoder/runtime is required. The private C++ helper uses the same
strict decoder as the PC port; verification checks original PPC block arithmetic
and independent Nintendo DSP sample reconstruction separately.
"""
import argparse
import hashlib
import json
import os
import struct
import subprocess
import zlib
from pathlib import Path
from dol import Dol

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_DOL = 'a88f43e9a1ca1e2c09ad48f106d9341825ac54ab'
MUSIC = ('CottClub', 'LogCabin', 'ExTrain', 'Ghost', 'Island', 'Kitchen', 'Lab',
         'banquet', 'Nautical', 'Scrap', 'Italy', 'Boxing', 'Hell')
ASSOCIATIONS = (5, 3, 9, 8, 1, 7, 4, 0, 6, 2, 11, 10, 12)


def source_tables():
    dol = Dol(ROOT/'baserom.dol')
    if dol.sha1 != EXPECTED_DOL:
        raise AssertionError('Original music tables require GTJE5L USA rev0')
    mapping = tuple(dol.read(0x80183618, 13))
    paths = tuple(dol.read(0x8018374b+n*40, 40).split(b'\0', 1)[0].decode('ascii') for n in range(13))
    if mapping != ASSOCIATIONS or paths != tuple(f'AUDMUSIC\\HMFILES\\{name.upper()}.GMH' for name in MUSIC):
        raise AssertionError('Original LoadAndInitMusic association tables changed')
    if dol.read(0x8007aef4, 16) != bytes.fromhex('7c9b23794182000c3800000048000020'):
        raise AssertionError('Original frontend music index-zero branch changed')
    return dol, mapping, paths


def inspect_header(path, bank_size):
    raw = path.read_bytes()
    if len(raw)<236 or raw[:4] != b'HMG\x01':
        raise AssertionError(f'Not original HMG1: {path.name}')
    records, count, reserved, at, cues_at = struct.unpack_from('>5I', raw, 4)
    if reserved or at != 24 or cues_at != at+records*200 or len(raw)!=cues_at+count*12:
        raise AssertionError(f'Invalid HMG1 structure: {path.name}')
    cues = [struct.unpack_from('>3I', raw, cues_at+n*12) for n in range(count)]
    if any(stream>=records or not 0<=start<end<=bank_size or start%0x8000 or end%0x8000 for stream,start,end in cues):
        raise AssertionError(f'Invalid HMG1 cue: {path.name}')
    return {'records': records, 'cues': [list(cue) for cue in cues],
            'dsp_headers': [{'stream': n, 'beat_bytes': struct.unpack_from('>I', raw, at+n*200+4)[0],
                             'channels': [list(struct.unpack_from('>7I',raw,at+n*200+8+ch*96)) for ch in range(2)]}
                            for n in range(records)]}


def hash_file(path):
    result = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024*1024), b''):
            result.update(block)
    return result.hexdigest()


def crc_file(path):
    crc = 0
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024*1024), b''):
            crc = zlib.crc32(block, crc)
    return crc


def build_helper(zig):
    output = ROOT/'build/research/audio/game_audio_exporter.exe'
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [str(zig), 'c++', '-target', 'x86-windows-gnu', '-O2', '-std=c++11',
               '-ffp-contract=off', '-fno-fast-math', '-fno-exceptions', '-fno-rtti',
               '-DWOTW_GAME_AUDIO_EXPORTER', '-I', str(ROOT/'include'),
               str(ROOT/'port/game_audio.cpp'), '-o', str(output)]
    env = dict(os.environ, ZIG_GLOBAL_CACHE_DIR=str(ROOT/'build/zig-global-cache'),
               ZIG_LOCAL_CACHE_DIR=str(ROOT/'build/research/audio/zig-local-cache'))
    subprocess.run(command, env=env, check=True)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zig', type=Path, required=True)
    parser.add_argument('--extract', action='store_true', help='Extract AUDMUSIC from the configured local image first')
    args = parser.parse_args()
    report_path = ROOT/'build/research/game-audio-export.json'
    report_path.parent.mkdir(parents=True,exist_ok=True)
    report_path.write_text('{"status":"running"}\n',encoding='utf-8')
    config = json.loads((ROOT/'tools/local/research-config.json').read_text(encoding='utf-8'))
    if args.extract:
        subprocess.run([config['dolphin_tool'],'extract','-i',config['image'],'-s','AUDMUSIC',
                        '-o',str(ROOT/'game/assets'),'-q'],check=True)
    dol, mapping, paths = source_tables()
    assets = ROOT/'game/assets/files'
    source = assets/'AUDMUSIC/HMFILES'
    if not source.is_dir():
        raise FileNotFoundError('Original AUDMUSIC is missing; run with --extract')
    disc_files = (ROOT/'game/files.txt').read_text(encoding='utf-8').splitlines()
    inventory = []
    for name in disc_files:
        if name.startswith(('AUDMUSIC/', 'AUDSoundFX/')) and not name.endswith('/') and not name.endswith('.scc'):
            inventory.append({'path': name, 'bytes': (assets/name).stat().st_size if (assets/name).is_file() else None})
    decoder = build_helper(args.zig.resolve(strict=True))
    dest = assets/'AUDMUSIC/PC'
    dest.mkdir(parents=True,exist_ok=True)
    tracks = []
    for track, name in enumerate(MUSIC):
        header, body = source/f'{name}.gmh', source/f'{name}.gmb'
        metadata = inspect_header(header, body.stat().st_size)
        output = dest/f'music_{track:02d}.wga'
        process = subprocess.run([str(decoder),'--decode-game-music',str(header),str(body),str(output)],
                                 capture_output=True,text=True,check=True,timeout=180)
        metadata.update(json.loads(process.stdout))
        tracks.append(dict(index=track,name=name,original_path=paths[track],metadata=metadata,
                           header_sha256=hash_file(header),bank_sha256=hash_file(body),
                           output=str(output.relative_to(ROOT)),output_bytes=output.stat().st_size,
                           output_sha256=hash_file(output),output_crc32=crc_file(output)))
        print(f'{name}: {metadata["frames"]} frames, loop {metadata["loop_start"]}..{metadata["loop_end"]}',flush=True)
    index = struct.pack('>4s2I20sI13I13I',b'WGI1',144,13,bytes.fromhex(dol.sha1),0,*mapping,
                        *(track['output_crc32'] for track in tracks))
    index += struct.pack('>I',zlib.crc32(index))
    (dest/'music_index.bin').write_bytes(index)
    report = dict(status='exported',dol_sha1=dol.sha1,frontend_track=0,arena_tracks=list(mapping),
                  source_table_addresses=['0x80183618','0x8018374B'],tracks=tracks,disc_audio_inventory=inventory,
                  index_sha256=hash_file(dest/'music_index.bin'),
                  source_sha256={name:hash_file(ROOT/name) for name in ('port/game_audio.h','port/game_audio.cpp','tools/export_game_audio.py')},
                  scope='Original HMG1 normal music only: menu and all 13 arena associations, ordered cue list, padded stereo block split, DSP ADPCM and stable-history looping. Repeated identical cue patterns are stored as their minimal audible period. Win/unlock stings, Vocal bank association, sound effects, commentary, original beat-quantized transition/fade timing and console mixer behavior are not implemented. WGA1 contains one source-history cycle followed by a repeatable warm-history cycle; streaming avoids loading full PCM banks into RAM.')
    report_path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(report_path)


if __name__=='__main__':
    main()
