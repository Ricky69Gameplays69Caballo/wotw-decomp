"""Check the PC Quick composition and its real Win32 keyboard integration."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report
from dol import Dol
from trace_quick_screen import quick_screen_bytes
from trace_level_selection import level_rules_bytes
from export_level_art import level_art_bytes
from export_kitchen import kitchen_bytes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe",type=Path,required=True)
    args = parser.parse_args()
    report_path = ROOT/"build/pc/quick-screen-verification.json"
    begin_report(report_path)
    executable,_,sha256 = validate_native_build(args.native_exe)
    root = ROOT/"game/assets/files"
    state = root/"GFX/FE/quick_screen.bin"
    if state.read_bytes()!=quick_screen_bytes():
        raise AssertionError("Quick initial state differs from the original constructor export")
    level_rules=root/"GFX/FE/level_rules.bin"
    if level_rules.read_bytes()!=level_rules_bytes():raise AssertionError("Arena unlock data differs from original defaults")
    level_art=root/"GFX/FE/level_art.bin"
    if level_art.read_bytes()!=level_art_bytes(root/"GFX/FE/LEVEL.gmf")[0]:raise AssertionError("Illustrated level data differs from original export")
    kitchen=root/"GFX/KITCHEN/kitchen_map.bin"
    if kitchen.read_bytes()!=kitchen_bytes(root/"GFX/KITCHEN/KITCHEN.gmf")[0]:raise AssertionError("Kitchen map differs from original geometry export")
    outputs = {}
    for command,name in (("--quick-game-test","quick-game-blue.png"),("--quick-game-window-test","quick-game-window.png")):
        path = ROOT/"build/research"/name
        result = subprocess.run([str(executable),command,str(root),str(path)],capture_output=True,text=True,timeout=60)
        if result.returncode:
            raise AssertionError(f"{command} failed ({result.returncode}): {result.stdout} {result.stderr}")
        if command!="--quick-game-test" and "Buffered repaint/resize check passed" not in result.stdout:
            raise AssertionError("Quick window did not pass buffered repaint/resize verification")
        raw=path.read_bytes()
        if raw[:8]!=b"\x89PNG\r\n\x1a\n":raise AssertionError("Quick capture is not a PNG")
        import struct
        size=struct.unpack_from(">2I",raw,16)
        expected=(1280,656) if command=="--quick-game-test" else (1180,650)
        if size!=expected:raise AssertionError(f"Unexpected Quick capture size: {size}")
        outputs[name]={"path":str(path.relative_to(ROOT)),"sha256":hashlib.sha256(raw).hexdigest(),"size":size}
        print(result.stdout.strip())
    sources=["tools/verify_quick_screen.py","tools/trace_quick_screen.py","tools/trace_level_selection.py","port/quick_screen.cpp","port/quick_screen.h",
             "port/frontend.cpp","port/font.cpp","port/texture_window.cpp","port/level_art.cpp","port/level_art.h","tools/export_level_art.py","tools/trace_gmf.py","port/kitchen_map.cpp","port/kitchen_map.h","tools/export_kitchen.py","tools/gmf_scene.py"]
    report={"status":"passed","dol_sha1":Dol(ROOT/"baserom.dol").sha1,"executable_sha256":sha256,
            "source_sha256":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in sources},
            "data":{"path":"GFX/FE/quick_screen.bin","sha256":hashlib.sha256(state.read_bytes()).hexdigest()},
            "level_data":{"path":"GFX/FE/level_rules.bin","sha256":hashlib.sha256(level_rules.read_bytes()).hexdigest()},
            "level_art_data":{"path":"GFX/FE/level_art.bin","sha256":hashlib.sha256(level_art.read_bytes()).hexdigest()},
            "kitchen_data":{"path":"GFX/KITCHEN/kitchen_map.bin","sha256":hashlib.sha256(kitchen.read_bytes()).hexdigest()},
            "window_verified":True,"buffered_repaint_verified":True,"resize_redraws":24,
            "screenshots":outputs,"languages_rendered":6,"idle_frames":220,
            "checks":["constructor export identity","character forward/back","portrait fade to Jerry",
                      "CPU/Off forward/back","team forward/back","lightning forward/back","mode Melee/Team/Tag",
                      "costume grid","native readiness rejection/dismissal","valid Start opens arena selection",
                      "arena Kitchen/Beach cycling, confirmation and pending-play dialog","grouped roster choices restored on arena Back",
                      "selected arena retained across Back and Start","original illustrated Kitchen/Beach layers and titles",
                      "Kitchen confirmation opens native 3D room; orbit changes pixels and reset restores them; Back returns to selector",
                      "Kitchen idle body poses change with time; camera reset preserves animation time; deterministic pose seek restores pixels",
                      "six-language arena captions",
                      "Back to Mode and reenter Quick through original activation","real Win32 key dispatch","language propagation",
                      "buffered redraw/resize pixel stability and GDI resource retention"],
            "scope":"PC Quick/illustrated arena compositions and kitchen 3D preview with native default-idle Tom/Jerry playback and recovered native input/frame/level logic; not original GPU/camera/carousel equivalence. Roster spawning, facial morphs, other animation states, player simulation, physics, hazards and combat unfinished."}
    report_path.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(f"Report: {report_path}")


if __name__=="__main__":main()
