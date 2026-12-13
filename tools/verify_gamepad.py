"""Verify XInput translation and simulated controller input in real game windows."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from native_pc import ROOT, validate_native_build
from ppc_harness import begin_report
from verify_textures import read_png


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--native-exe', type=Path, required=True)
    args = p.parse_args()
    output = ROOT/'build/pc/gamepad-verification.json'
    begin_report(output)
    native, _, executable_sha = validate_native_build(args.native_exe)
    def run(*parameters, expected=0):
        r = subprocess.run([str(native), *map(str, parameters)], capture_output=True, text=True,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), timeout=90)
        if r.returncode != expected:
            raise AssertionError(f'{parameters}: exit {r.returncode}\n{r.stdout}\n{r.stderr}')
        return r.stdout
    text = run('--gamepad-test')
    match = re.search(r'Gamepad adapter checks passed: (\d+);', text)
    if not match or int(match[1]) < 28:
        raise AssertionError('Controller translation/source merge tests did not finish')
    run('--gamepad-test', 'extra', expected=25)
    windows = []
    for command in ('--player-gamepad-window-test', '--quick-gamepad-window-test'):
        image = ROOT/'build/research'/(command[2:]+'.png')
        result = run(command, ROOT/'game/assets/files', image)
        if 'Gamepad Win32 routing passed:' not in result or 'Buffered repaint/resize check passed' not in result:
            raise AssertionError('Controller did not exercise native window/input routing')
        if read_png(image)[:2] != (1180, 650):
            raise AssertionError('Invalid controller window capture')
        windows.append(dict(command=command, stdout=result.strip(), screenshot_sha256=hashlib.sha256(image.read_bytes()).hexdigest()))
    sources = ['port/gamepad.cpp', 'port/gamepad.h', 'port/texture_window.cpp', 'port/gmf_textures.h',
               'port/kitchen_map.cpp', 'port/kitchen_map.h', 'port/frontend.cpp', 'port/core_host.cpp',
               'tools/build_pc_core.py', 'tools/verify_gamepad.py']
    report = dict(status='passed', executable_sha256=executable_sha, adapter_checks=int(match[1]), device_probe=text.strip(),
                  windows=windows, source_sha256={s: hashlib.sha256((ROOT/s).read_bytes()).hexdigest() for s in sources},
                  scope='One active XInput-compatible controller: menu selection, digital stick/D-pad movement, '
                        'walk/jump/air jump/belly/punch/berserk/pause/actor/browser/back mappings; neutral rearming, '
                        'input-source union and disconnect/focus cleanup. Real windows receive simulated controller '
                        'states through the production translator/dispatcher. No physical play session, rumble, '
                        'remapping, generic DirectInput or simultaneous multiplayer claim.')
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(text.strip())
    print('Two native controller windows passed; physical gameplay is not claimed.')
    print(output)


if __name__ == '__main__':
    main()
