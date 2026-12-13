"""Extract frontend/font and kitchen assets from the user's verified local image."""
import argparse
import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT, begin_report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--dolphin-tool", type=Path, required=True)
    parser.add_argument("--native-exe", type=Path, required=True)
    parser.add_argument("--zig", type=Path, help="Compiler for the original music decoder/exporter")
    parser.add_argument("--existing-assets", action="store_true", help="Use already extracted game files; still rebuild and verify portable exports")
    args = parser.parse_args()
    report_path = ROOT / "build/pc/asset-verification.json"
    begin_report(report_path)
    image, tool = args.image.resolve(strict=True), args.dolphin_tool.resolve(strict=True)
    executable, _, executable_sha256 = validate_native_build(args.native_exe)
    dol = Dol(ROOT / "baserom.dol")
    setup = json.loads((ROOT / "game/manifest.json").read_text(encoding="utf-8"))
    if setup.get("sha1") != dol.sha1 or Path(setup["source_image"]).resolve() != image:
        raise ValueError("Run setup_local.py for this image before extracting PC assets")
    destination = ROOT / "game/assets"
    commands = []
    selected_assets = () if args.existing_assets else ("GFX/FE", "GFX/OSD", "GFX/SFX/FONT.gmf", "GFX/KITCHEN", "GFX/HAUNTED", "GFX/SCRAP", "GFX/SHIP", "GFX/CABIN", "GFX/BANQUET", "GFX/ISLAND", "GFX/BUILDING", "GFX/LAB", "GFX/WILDWEST", "GFX/BOXING", "GFX/MARKET", "GFX/HELL", "GFX/CAST/TOM/tom.GCD", "GFX/CAST/JERRY/JERRY.GCD", "AUDMUSIC")
    for selected in selected_assets:
        command = [str(tool), "extract", "-i", str(image), "-s", selected, "-o", str(destination), "-q"]
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode:
            raise RuntimeError(f"DolphinTool extraction failed for {selected}: {result.stderr[-2000:]}")
        commands.append(command)
    asset_root = destination / "files"
    music_zig = args.zig or Path(json.loads((ROOT/"tools/local/research-config.json").read_text(encoding="utf-8"))["zig"])
    subprocess.run([sys.executable, str(ROOT/"tools/export_game_audio.py"), "--zig", str(music_zig)], check=True)
    from trace_options import OptionsTrace, options_bytes
    (asset_root / "GFX/FE/options_menu.bin").write_bytes(options_bytes(OptionsTrace()))
    from trace_fight_settings import FightTrace, fight_bytes
    (asset_root / "GFX/FE/fight_settings.bin").write_bytes(fight_bytes(FightTrace()))
    from trace_audio_menu import AudioTrace, audio_bytes
    (asset_root / "GFX/FE/audio_menu.bin").write_bytes(audio_bytes(AudioTrace()))
    from trace_quick_screen import quick_screen_bytes
    (asset_root / "GFX/FE/quick_screen.bin").write_bytes(quick_screen_bytes())
    from trace_level_selection import level_rules_bytes
    (asset_root / "GFX/FE/level_rules.bin").write_bytes(level_rules_bytes())
    from export_level_art import level_art_bytes
    level_art, _ = level_art_bytes(asset_root / "GFX/FE/LEVEL.gmf")
    (asset_root / "GFX/FE/level_art.bin").write_bytes(level_art)
    from export_player_markers import main as export_player_markers
    export_player_markers()
    from export_battle_hud import export_all_huds
    export_all_huds()
    from export_arenas import export_arena, ARENAS
    for arena in ARENAS:
        export_arena(arena)
    from export_characters import character_bytes,idle_bytes,CHARACTERS
    from export_character_animations import write_bank
    for relative in CHARACTERS:
        path=asset_root/"GFX/CAST"/relative
        loaded={};model,_=character_bytes(path,idle_dump=loaded);path.with_suffix(".wcm").write_bytes(model)
        motion,_=idle_bytes(path,model,loaded);path.with_suffix(".wca").write_bytes(motion)
        write_bank(path,model,motion,loaded)
    files = sorted((asset_root / "GFX/FE").glob("*.gmf")) + [asset_root / "GFX/SFX/FONT.gmf"]
    if len(files) != 19 or not all(path.is_file() for path in files):
        raise ValueError("Expected the target build's 18 frontend containers and one font container")
    containers = []
    for path in files:
        data = path.read_bytes()
        if len(data) < 64 or data[:4] != b"GMF2":
            raise ValueError(f"Unexpected/truncated frontend container: {path}")
        header_words = struct.unpack_from(">16I", data)
        if header_words[3] != len(data):
            raise ValueError(f"GMF2 length field does not match file size: {path}")
        relative = path.relative_to(asset_root)
        logical = str(relative.with_suffix(".PS2")).replace("/", "\\")
        check = subprocess.run([str(executable), "--inspect-asset", str(asset_root), logical],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if check.returncode:
            raise RuntimeError(f"Native asset inspection failed: {relative}: {check.stderr}")
        containers.append({"path": relative.as_posix(), "logical_path": logical,
                           "size": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                           "header_words_be": [f"0x{word:08x}" for word in header_words]})
    # Exercise file-reader failures on disposable fixtures, not on game assets.
    rejected = []
    with tempfile.TemporaryDirectory(prefix="wotw-asset-check-") as folder:
        fixture = Path(folder) / "BAD.GMF"
        bad_headers = [("truncated_header", b"GMF2", 22),
                       ("incorrect_magic", b"BAD!" + bytes(60), 22),
                       ("incorrect_declared_size", b"GMF2" + bytes(60), 23)]
        for name, data, expected_code in bad_headers:
            fixture.write_bytes(data)
            check = subprocess.run([str(executable), "--inspect-asset", folder, "bad.ps2"],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if check.returncode != expected_code:
                raise AssertionError(f"Native asset reader did not reject {name}: {check.returncode}")
            rejected.append(name)
        for logical in ("no_extension", "../BAD.PS2", "GFX\\..\\BAD.PS2"):
            check = subprocess.run([str(executable), "--inspect-asset", folder, logical],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if check.returncode != 20:
                raise AssertionError(f"Native asset reader accepted invalid path: {logical}")
            rejected.append(logical)
    report = {"status": "passed", "dol_sha1": dol.sha1, "image": str(image),
              "asset_root": str(asset_root), "executable_sha256": executable_sha256,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in
                                ["tools/prepare_pc_assets.py", "tools/export_player_markers.py", "tools/export_battle_hud.py", "tools/trace_battle_hud.py", "tools/export_character_animations.py", "tools/trace_options.py", "tools/trace_fight_settings.py", "tools/trace_audio_menu.py", "tools/trace_frontend.py", "tools/trace_fonts.py", "tools/ppc_harness.py", "tools/dol.py", "tools/trace_quick_screen.py", "tools/verify_quick_frames.py", "tools/verify_quick_characters.py", "tools/verify_quick_widgets.py", "tools/verify_quick_selection.py", "tools/trace_quick_match.py", "tools/trace_level_selection.py", "tools/export_level_art.py", "tools/trace_gmf.py", "tools/export_kitchen.py", "tools/export_arenas.py", "tools/gmf_scene.py", "tools/export_characters.py"]},
              "extract_commands": commands, "existing_assets": args.existing_assets, "container_count": len(containers), "containers": containers,
              "invalid_inputs_rejected": rejected,
              "scope": "Native path translation, file access and GMF2 header/length validation; no texture or geometry decoding"}
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Native asset inspection passed: {len(containers)} GMF2 containers ({sum(c['size'] for c in containers):,} bytes)")
    print(f"Assets: {asset_root}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
