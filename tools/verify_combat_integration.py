"""Verify the two-actor combat and battle pause adapters in the current PC build."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report
from verify_textures import read_png


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-exe', type=Path, required=True)
    args = parser.parse_args()
    report_path = ROOT/'build/pc/combat-integration-verification.json'
    begin_report(report_path)
    native, _, executable_sha = validate_native_build(args.native_exe)
    assets = ROOT/'game/assets/files'
    folder = ROOT/'build/research/combat-pause'
    folder.mkdir(parents=True, exist_ok=True)
    results = []
    commands = [
        ('--player-combat-test', folder, r'Combat integration checks passed: (\d+)'),
        ('--player-controls-test', None, r'Player control checks passed: (\d+)'),
        ('--player-jump-test', None, r'Player jump checks passed: (\d+)'),
        ('--player-belly-test', None, r'Player belly-flop checks passed: (\d+)'),
        ('--player-punch-test', None, r'Player punch checks passed: (\d+)'),
        ('--player-berserk-test', None, r'Player berserk checks passed: (\d+)'),
        ('--battle-hud-test', folder/'hud.png', r'Battle HUD integration checks passed: (\d+)'),
        ('--player-pause-window-test', folder/'pause-window.png', r'Battle pause menu integration passed\.'),
        ('--player-pause-leave-window-test', folder/'pause-leave.png', r'Battle pause Exit Arena closed its own window\.'),
        ('--quick-game-test', folder/'quick.png', r'Quick Game native presentation/input test passed'),
    ]
    for command, output, pattern in commands:
        params = [str(native), command, str(assets)]
        if output is not None:
            params.append(str(output))
        result = subprocess.run(params, capture_output=True, text=True, timeout=90)
        match = re.search(pattern, result.stdout)
        if result.returncode or not match:
            raise AssertionError(f'{command}: exit={result.returncode}\n{result.stdout}\n{result.stderr}')
        if 'window-test' in command and 'Buffered repaint/resize check passed' not in result.stdout:
            raise AssertionError(f'{command}: missing native repaint verification')
        if command == '--player-pause-window-test' and 'Battle pause Win32 routing passed' not in result.stdout:
            raise AssertionError('Pause did not exercise real timer/key routing')
        if command == '--quick-game-test' and 'pause Restart/Return to selection cleanup' not in result.stdout:
            raise AssertionError('Quick Game did not check all thirteen pause exit/restart paths')
        results.append({'command': command, 'checks': int(match[1]) if match.lastindex else None,
                        'stdout': result.stdout.strip()})
        print(result.stdout.strip())
    snapshots = []
    for name in ('tom-combo.png', 'jerry-combo.png', 'pause-window.png', 'pause-leave.png', 'hud.png'):
        path = folder/name
        width, height, rgba = read_png(path)
        expected = (1180, 650) if name.startswith('pause-') else (1280, 656)
        if (width, height) != expected or any(rgba[i] != 255 for i in range(3, len(rgba), 4)):
            raise AssertionError(f'Invalid combat/pause snapshot: {name}')
        snapshots.append({'path': str(path.relative_to(ROOT)), 'size': [width, height], 'sha256': sha(path)})
    sources = ['port/kitchen_map.cpp', 'port/kitchen_map.h', 'port/player_combat.cpp', 'port/player_combat.h',
               'port/player_damage.cpp', 'port/player_damage.h', 'port/pause_menu.cpp', 'port/pause_menu.h',
               'port/quick_screen.cpp', 'port/texture_window.cpp', 'port/gmf_textures.h',
               'port/core_host.cpp', 'tools/build_pc_core.py', 'tools/verify_combat_integration.py']
    asset_names = ['GFX/CAST/TOM/tom.GCD', 'GFX/CAST/TOM/tom.wcb', 'GFX/CAST/JERRY/JERRY.GCD',
                   'GFX/CAST/JERRY/JERRY.wcb', 'GFX/OSD/OSD.gmf', 'GFX/KITCHEN/kitchen_map.bin']
    report = {'status': 'passed', 'dol_sha1': Dol(ROOT/'baserom.dol').sha1, 'executable_sha256': executable_sha,
              'source_sha256': {name: sha(ROOT/name) for name in sources},
              'assets': {name: sha(assets/name) for name in asset_names},
              'native_commands': results, 'snapshots': snapshots,
              'scope': 'Two preview actors: live original unarmed punch/belly contact gates and animated sockets, '
                       'damage, hurt/launch/flatten clips, guarded knockback/landing, defeat pose, meter and HUD; '
                       'fixed-step and existing input regressions; battle pause real Win32 routing; all thirteen '
                       'Quick Game Restart/Return to selection paths. Helper differential reports separately '
                       'verify original arithmetic and PPC branches. Full TEC collision, remaining roster, '
                       'CPU/multiplayer and match/respawn/results flow remain unfinished.'}
    report_path.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(report_path)


if __name__ == '__main__':
    main()
