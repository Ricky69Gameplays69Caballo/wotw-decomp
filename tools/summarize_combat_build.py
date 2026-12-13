"""Bind the current combat/pause/music increment to its actual passing reports."""
import hashlib
import json
from pathlib import Path
from dol import Dol
from native_pc import ROOT, validate_native_build
from ppc_harness import begin_report


def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024*1024), b''):
            value.update(block)
    return value.hexdigest()


def main():
    output = ROOT/'build/research/combat-pause-music-summary.json'
    begin_report(output)
    _, _, executable_sha = validate_native_build(ROOT/'build/pc/wotw_core.exe')
    original_sha = Dol(ROOT/'baserom.dol').sha1
    assets = ROOT/'game/assets/files'
    reports = {}
    for name in ('player-combat', 'player-damage', 'pause-menu', 'combat-integration',
                 'battle-hud', 'quick-screen', 'all-arenas', 'audio-menu', 'game-audio', 'pc-settings', 'gamepad', 'player-markers'):
        path = ROOT/f'build/pc/{name}-verification.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        if (data.get('status') != 'passed' or
                data.get('executable_sha256', data.get('native_executable_sha256')) != executable_sha or
                data.get('dol_sha1', original_sha) != original_sha or not data.get('source_sha256')):
            raise ValueError(f'{name}: missing or stale current-build report')
        for source, expected in data['source_sha256'].items():
            if digest(ROOT/source) != expected:
                raise ValueError(f'{name}: stale source {source}')
        for source, expected in data.get('assets', data.get('asset_sha256', {})).items():
            if digest(assets/source) != expected:
                raise ValueError(f'{name}: changed asset {source}')
        for key in ('data', 'level_data', 'level_art_data', 'kitchen_data'):
            if key in data and digest(assets/data[key]['path']) != data[key]['sha256']:
                raise ValueError(f'{name}: changed {key}')
        reports[name] = {'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(path)}
    music = json.loads((ROOT/'build/pc/game-audio-verification.json').read_text(encoding='utf-8'))
    export_path = ROOT/'build/research/game-audio-export.json'
    if music['export_report_sha256'] != digest(export_path):
        raise ValueError('Music export changed after verification')
    exported = json.loads(export_path.read_text(encoding='utf-8'))
    if exported['status'] != 'exported' or exported['dol_sha1'] != original_sha:
        raise ValueError('Music export is not bound to this original image')
    for track in exported['tracks']:
        stem = assets/'AUDMUSIC/HMFILES'/track['name']
        for path, expected in ((ROOT/track['output'], track['output_sha256']),
                               (stem.with_suffix('.gmh'), track['header_sha256']),
                               (stem.with_suffix('.gmb'), track['bank_sha256'])):
            if digest(path) != expected:
                raise ValueError(f'Changed original/exported track: {path.name}')
    result = {'status': 'passed', 'executable_sha256': executable_sha, 'dol_sha1': original_sha,
              'reports': reports, 'summary_source_sha256': digest(Path(__file__)),
              'scope': 'Original overhead player markers and committed visibility, current PC preferences and single XInput controller adapter, plus two-actor normal unarmed combat, damage/HUD, PC pause, all thirteen static '
                       'arena controls/transitions and original music; original helper differential and '
                       'independent PCM checks plus native/Win32 integration. No full matching game, '
                       'complete fight lifecycle, CPU, multiplayer or original TEC collision claim.',
              'historical_baselines': 'Older full-project and exhaustive all-180-clip reports retain their '
                                      'original hashes. They are not current-build validation.'}
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(f'Current combat/pause/music build verified: {executable_sha}; {len(reports)} focused reports.')
    print(output)


if __name__ == '__main__':
    main()
