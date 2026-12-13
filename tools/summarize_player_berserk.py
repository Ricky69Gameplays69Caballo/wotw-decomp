"""Bind focused berserk validation to its actual build, reports and preview."""
import hashlib
import json
from pathlib import Path
from check_verified_report import current_report
from native_pc import validate_native_build
from ppc_harness import ROOT,begin_report

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    output=ROOT/'build/research/player-berserk-summary.json';begin_report(output)
    native=ROOT/'build/pc/wotw_core.exe';_,_,sha=validate_native_build(native)
    reports={}
    for name in ('berserk','motion','jump','belly','punch'):
        path=ROOT/f'build/pc/player-{name}-verification.json'
        if not current_report(path,native):raise AssertionError(f'Stale {name} report')
        data=json.loads(path.read_text());reports[name]=dict(path=path.relative_to(ROOT).as_posix(),sha256=digest(path),
            control_checks=data['control_checks'],window_verified=data['window_verified'])
    path=ROOT/'build/pc/selected-character-animation-verification.json'
    if not current_report(path,native):raise AssertionError('Stale selected-animation report')
    data=json.loads(path.read_text())
    if data.get('selected_clip_ids')!=[57]:raise AssertionError('Expected both berserk activation clips')
    reports['selected_animation']=dict(path=path.relative_to(ROOT).as_posix(),sha256=digest(path),selected_clip_ids=[57])
    path=ROOT/'build/research/player-berserk-preview-verification.json';preview=json.loads(path.read_text())
    gif=ROOT/'build/research/tom-jerry-berserk.gif'
    if preview['status']!='passed' or preview['executable_sha256']!=sha or preview['gif_sha256']!=digest(gif):raise AssertionError('Stale visual preview')
    if preview['source_sha256']!=digest(ROOT/'tools/render_player_berserk_preview.py'):raise AssertionError('Stale preview source')
    for name,expected in preview['native_png_sha256'].items():
        if digest(ROOT/'build/research/player-berserk-frames'/name)!=expected:raise AssertionError('Stale native frame')
    output.write_text(json.dumps(dict(status='passed',executable_sha256=sha,reports=reports,
        preview=dict(path=gif.relative_to(ROOT).as_posix(),sha256=digest(gif),verification_sha256=digest(path)),
        controls='KitchenMap.cmd, F for player controls, G preview refill, Q berserk, Tab switches character.',
        scope='Focused current-build berserk, movement/jump/punch/belly regressions and two original activation clips. G is a preview refill; combat hits/damage/scoring, particles, facial expressions, audio and full original lighting remain unfinished.',
        full_project_baseline='Historical only: build/research/summary.json and the exhaustive animation report describe an older build; no current full-project or all-180-clips claim.',
        source_sha256=digest(Path(__file__))),indent=2)+'\n',encoding='utf-8')
    print(f'Current focused berserk build verified: {sha}; five player suites, two original clips and 80-frame native preview.')

if __name__=='__main__':main()
