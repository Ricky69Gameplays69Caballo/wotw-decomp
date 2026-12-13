"""Build the recovered logic as a standalone native Windows x86 executable."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zig", type=Path, required=True)
    args = parser.parse_args()
    zig = args.zig.resolve(strict=True)
    output = ROOT / "build/pc/wotw_core.exe"
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest_path = output.parent / "build.json"
    manifest_path.write_text(json.dumps({"status": "building", "reason": "This build has not completed its native self-test"}, indent=2)+"\n", encoding="utf-8")
    sources = ["port/core_host.cpp", "port/asset_reader.cpp", "port/gmf_textures.cpp", "port/png_writer.cpp",
               "port/texture_window.cpp", "port/font.cpp", "port/frontend.cpp", "port/menu_navigation.cpp", "port/mode_menu.cpp", "port/options_menu.cpp", "port/fight_settings.cpp", "port/audio_menu.cpp", "port/quick_match.cpp", "port/quick_selection.cpp", "port/quick_widgets.cpp", "research/asset_path_candidates.cpp", "research/rng_candidates.cpp",
               "research/event_candidates.cpp", "research/event_callback_fixture.cpp", "port/quick_characters.cpp",
               "port/quick_animation.cpp", "port/quick_portrait_animation.cpp", "port/quick_frames.cpp", "port/quick_sine.cpp", "port/quick_screen.cpp", "port/level_selection.cpp", "port/level_art.cpp", "port/kitchen_map.cpp", "port/player_motion.cpp", "port/battle_hud.cpp", "port/arena_descriptors.cpp", "port/pause_menu.cpp", "port/player_combat.cpp", "port/player_damage.cpp", "port/game_audio.cpp", "port/pc_settings.cpp", "port/gamepad.cpp", "port/player_markers.cpp"]
    command = [str(zig), "c++", "-target", "x86-windows-gnu", "-O2", "-std=c++11",
               "-ffp-contract=off", "-fno-fast-math", "-fno-exceptions", "-fno-rtti",
               "-DWOTW_NATIVE_CORE", "-I", str(ROOT / "include"), "-I", str(ROOT / "research"),
               *[str(ROOT / source) for source in sources], "-luser32", "-lgdi32", "-o", str(output)]
    subprocess.run(command, check=True)
    manifest = {"status": "compiled", "target": "x86-windows-gnu", "executable": str(output),
                "executable_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
                "zig_version": subprocess.check_output([str(zig), "version"], text=True).strip(),
                "command": command,
                "source_sha256": {source: hashlib.sha256((ROOT / source).read_bytes()).hexdigest()
                                  for source in [*sources, "port/asset_reader.h", "port/gmf_textures.h", "port/font.h", "port/frontend.h", "port/menu_navigation.h", "port/mode_menu.h", "port/options_menu.h", "port/fight_settings.h", "port/audio_menu.h", "port/quick_match.h", "port/quick_selection.h", "port/quick_widgets.h", "research/event_layout.h", "include/types.h",
                                                 "include/DUN_Events.h", "tools/build_pc_core.py", "port/quick_characters.h",
                                                 "port/quick_animation.h", "port/quick_portrait_animation.h", "port/quick_frames.h", "port/quick_sine.h", "port/quick_screen.h", "port/level_selection.h", "port/level_art.h", "port/kitchen_map.h", "port/player_motion.h", "port/battle_hud.h", "port/arena_descriptors.h", "port/pause_menu.h", "port/player_combat.h", "port/player_damage.h", "port/game_audio.h", "port/pc_settings.h", "port/gamepad.h", "port/player_markers.h"]},
                "scope": "Native recovered logic, original texture/font/localization menus, Quick Game selection, all 13 static arena previews, original Tom/Jerry models and all body clips. Keyboard movement/jump/air jump, timed unarmed punch chains and belly flop use original source gates and animated sockets with 3D sphere contact. Two actors have live normal damage, defense, trailing health, hurt/launch/flatten clips, outgoing invulnerability, combat berserk awards and original defeat bindings. Recovered kick forces combine with preview gravity/flat floor guards; defeat poses hold until round/results flow is ported. Original camera-facing player-number markers attach to animated Tom/Jerry joints and obey the saved Player markers preference. Original battle HUD and a PC blue/gold Resume/Restart/Return pause overlay use original artwork. Music uses original menu/arena associations and locally decoded segmented DSP banks with PCM loops, software gain, pause/resume and optional Windows output. G is a developer meter refill. Temporary cameras/spawns, flat floor movement/contact, software lighting and actor update ordering remain PC adaptations. PC language, confirmed audio/fight preferences persist in a versioned atomic local file. Basic single XInput controller navigation/actions, digital stick movement and input-source merging are PC adapters. Full TEC collision/platforms, remaining roster/costumes, AI/multiplayer, weapons, map hazards, effects/voices, campaign, saves, round results, full controller mapping/rumble and original complete render/fade/state flows remain unfinished."}
    manifest_path.write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    try:
        subprocess.run([str(output), "--self-test"], check=True)
    except OSError as error:
        manifest.update(status="compiled_runtime_blocked" if getattr(error, "winerror", None)==4551 else "runtime_failed",
                        windows_error=getattr(error, "winerror", None), reason=str(error))
        manifest_path.write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
        raise
    except subprocess.CalledProcessError as error:
        manifest.update(status="runtime_failed", reason=str(error))
        manifest_path.write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
        raise
    manifest["status"] = "built"
    manifest_path.write_text(json.dumps(manifest, indent=2)+"\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
