"""Summarize only passing results that still match the current source files."""
import hashlib
import json
from dol import Dol
from ppc_harness import ROOT, begin_report
from native_pc import validate_native_build


def main():
    output = ROOT / "build/research/summary.json"
    begin_report(output)
    dol = Dol(ROOT / "baserom.dol")
    suites, native_sha256 = {}, None
    for name, filename in [("rng", "rng-verification.json"),
                           ("events", "event-verification.json"),
                           ("asset_paths", "asset-path-verification.json")]:
        report = json.loads((ROOT / "build/research" / filename).read_text(encoding="utf-8"))
        if report.get("status") != "passed" or report.get("dol_sha1") != dol.sha1:
            raise ValueError(f"{name}: no passing report for the current executable")
        if not report.get("source_sha256"):
            raise ValueError(f"{name}: report has no source hashes; rerun verification")
        for relative, expected in report["source_sha256"].items():
            actual = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
            if actual != expected:
                raise ValueError(f"{name}: report is stale for {relative}; rerun verification")
        native = report.get("native_windows", {})
        if native.get("verified"):
            if native_sha256 is None:
                _, _, native_sha256 = validate_native_build(ROOT / "build/pc/wotw_core.exe")
            if native.get("executable_sha256") != native_sha256 or native.get("calls") != report["total_calls"]:
                raise ValueError(f"{name}: native verification is stale or incomplete; rerun verification")
        suites[name] = {"calls": report["total_calls"], "routines": len(report["calls_compared"]),
                        "callbacks": report.get("callbacks_compared", 0),
                        "native_windows_calls": native.get("calls", 0) if native.get("verified") else 0}
    asset_count, texture_summary, font_summary, frontend_summary, navigation_summary, mode_summary, options_summary, fight_summary, audio_summary, quick_summary, selection_summary, widget_summary = 0, None, None, None, None, None, None, None, None, None, None, None
    character_summary = None
    frame_summary = None
    screen_summary = None
    level_summary = None
    level_art_summary = None
    kitchen_summary = None
    model_summary = None
    idle_summary = None
    animations_summary = None
    motion_summary = None
    jump_summary = None
    belly_summary = None
    punch_summary = None
    berserk_summary = None
    hud_summary = None
    arena_summary = None
    if native_sha256 is not None:
        assets = json.loads((ROOT / "build/pc/asset-verification.json").read_text(encoding="utf-8"))
        if assets.get("status") != "passed" or assets.get("dol_sha1") != dol.sha1 or assets.get("executable_sha256") != native_sha256:
            raise ValueError("Native asset report is stale; run prepare_pc_assets.py")
        for relative, expected in assets["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native asset report is stale for {relative}")
        for container in assets["containers"]:
            path = ROOT / "game/assets/files" / container["path"]
            if hashlib.sha256(path.read_bytes()).hexdigest() != container["sha256"]:
                raise ValueError(f"Extracted asset changed since native inspection: {container['path']}")
        asset_count = len(assets["containers"])
        textures = json.loads((ROOT / "build/pc/texture-verification.json").read_text(encoding="utf-8"))
        if textures.get("status") != "passed" or textures.get("dol_sha1") != dol.sha1 or textures.get("executable_sha256") != native_sha256:
            raise ValueError("Native texture report is stale; run verify_textures.py")
        for relative, expected in textures["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native texture report is stale for {relative}")
        for container in textures["containers"]:
            path = ROOT / "game/assets/files" / container["path"]
            if hashlib.sha256(path.read_bytes()).hexdigest() != container["sha256"]:
                raise ValueError(f"Texture source changed since decoding: {container['path']}")
        reference = ROOT / "tools/local/texture-reference/texture_oracle.exe"
        if hashlib.sha256(reference.read_bytes()).hexdigest() != textures["reference"]["executable_sha256"]:
            raise ValueError("Independent pixel reference differs from verified build")
        texture_summary = {key: textures[key] for key in ("container_count", "texture_count", "pixels_compared", "asset_pixels_compared", "formats_verified")}
        texture_summary["window_verified"] = textures["window_test"]["passed"]
        fonts = json.loads((ROOT / "build/pc/font-verification.json").read_text(encoding="utf-8"))
        if fonts.get("status") != "passed" or fonts.get("dol_sha1") != dol.sha1 or fonts.get("executable_sha256") != native_sha256:
            raise ValueError("Native font report is stale; run verify_fonts.py")
        for relative, expected in fonts["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native font report is stale for {relative}")
        metrics = ROOT / "game/assets/files" / fonts["metrics"]["path"]
        if hashlib.sha256(metrics.read_bytes()).hexdigest() != fonts["metrics"]["sha256"]:
            raise ValueError("Extracted font metrics changed since verification")
        font_summary = {key: fonts[key] for key in ("glyph_records", "styles", "text_cases", "quads_compared", "widths_compared", "formatted_text_cases", "formatted_quads_compared", "scene_pixels_compared")}
        font_summary["window_verified"] = fonts["window_test"]["passed"]
        frontend = json.loads((ROOT / "build/pc/frontend-verification.json").read_text(encoding="utf-8"))
        if frontend.get("status") != "passed" or frontend.get("dol_sha1") != dol.sha1 or frontend.get("executable_sha256") != native_sha256:
            raise ValueError("Native frontend report is stale; run verify_frontend.py")
        for relative, expected in frontend["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native frontend report is stale for {relative}")
        data = ROOT / "game/assets/files" / frontend["data"]["path"]
        if hashlib.sha256(data.read_bytes()).hexdigest() != frontend["data"]["sha256"]:
            raise ValueError("Extracted frontend data changed since verification")
        frontend_summary = {key: frontend[key] for key in ("languages", "string_records", "string_lookup_cases", "label_cases", "label_quads_compared", "render_cases", "render_quads_compared", "panels_compared", "mode_records", "footer_records", "frame_cases", "scene_pixels_compared", "window_verified")}
        navigation = json.loads((ROOT / "build/pc/menu-navigation-verification.json").read_text(encoding="utf-8"))
        if navigation.get("status") != "passed" or navigation.get("dol_sha1") != dol.sha1 or navigation.get("executable_sha256") != native_sha256:
            raise ValueError("Native menu navigation report is stale; run verify_menu_navigation.py")
        for relative, expected in navigation["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native menu navigation report is stale for {relative}")
        navigation_summary = {key: navigation[key] for key in ("functions", "calls_compared", "total_calls", "sound_requests_compared", "eligibility_masks_exhausted", "stateful_steps", "malformed_cases_rejected")}
        mode = json.loads((ROOT / "build/pc/mode-menu-verification.json").read_text(encoding="utf-8"))
        if mode.get("status") != "passed" or mode.get("dol_sha1") != dol.sha1 or mode.get("executable_sha256") != native_sha256:
            raise ValueError("Native mode menu report is stale; run verify_mode_menu.py")
        for relative, expected in mode["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native mode menu report is stale for {relative}")
        mode_summary = {key: mode[key] for key in ("functions", "entry_cases", "process_cases", "total_calls", "destination_counts", "effect_counts", "stateful_steps", "malformed_cases_rejected")}
        options = json.loads((ROOT / "build/pc/options-menu-verification.json").read_text(encoding="utf-8"))
        if options.get("status") != "passed" or options.get("dol_sha1") != dol.sha1 or options.get("executable_sha256") != native_sha256:
            raise ValueError("Native Options report is stale; run verify_options_menu.py")
        for relative, expected in options["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native Options report is stale for {relative}")
        data = ROOT / "game/assets/files" / options["data"]["path"]
        if hashlib.sha256(data.read_bytes()).hexdigest() != options["data"]["sha256"]:
            raise ValueError("Extracted Options data changed since verification")
        options_summary = {key: options[key] for key in ("process_calls", "destination_counts", "boundary_effects_compared", "stateful_steps", "malformed_cases_rejected", "malformed_assets_rejected", "render_cases", "render_quads_compared", "composite_pixels_compared", "window_verified")}
        fight = json.loads((ROOT / "build/pc/fight-settings-verification.json").read_text(encoding="utf-8"))
        if fight.get("status") != "passed" or fight.get("dol_sha1") != dol.sha1 or fight.get("executable_sha256") != native_sha256:
            raise ValueError("Native Fight Settings report is stale; run verify_fight_settings.py")
        for relative, expected in fight["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native Fight Settings report is stale for {relative}")
        data = ROOT / "game/assets/files" / fight["data"]["path"]
        if hashlib.sha256(data.read_bytes()).hexdigest() != fight["data"]["sha256"]:
            raise ValueError("Extracted Fight Settings data changed since verification")
        fight_summary = {key: fight[key] for key in ("entry_cases", "process_cases", "total_calls", "destination_counts", "boundary_effects_compared", "stateful_steps", "malformed_cases_rejected", "malformed_assets_rejected", "render_cases", "render_quads_compared", "composite_pixels_compared", "window_verified")}
        audio = json.loads((ROOT / "build/pc/audio-menu-verification.json").read_text(encoding="utf-8"))
        if audio.get("status") != "passed" or audio.get("dol_sha1") != dol.sha1 or audio.get("executable_sha256") != native_sha256:
            raise ValueError("Native Audio report is stale; run verify_audio_menu.py")
        for relative, expected in audio["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native Audio report is stale for {relative}")
        data = ROOT / "game/assets/files" / audio["data"]["path"]
        if hashlib.sha256(data.read_bytes()).hexdigest() != audio["data"]["sha256"]:
            raise ValueError("Extracted Audio data changed since verification")
        audio_summary = {key: audio[key] for key in ("entry_cases", "process_cases", "volume_setter_cases", "total_calls", "destination_counts", "boundary_effects_compared", "stateful_steps", "malformed_cases_rejected", "malformed_assets_rejected", "render_cases", "render_quads_compared", "composite_pixels_compared", "window_verified")}
        quick = json.loads((ROOT / "build/pc/quick-match-verification.json").read_text(encoding="utf-8"))
        if quick.get("status") != "passed" or quick.get("dol_sha1") != dol.sha1 or quick.get("executable_sha256") != native_sha256:
            raise ValueError("Native Quick match report is stale; run verify_quick_match.py")
        for relative, expected in quick["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native Quick match report is stale for {relative}")
        data = ROOT / "game/assets/files" / quick["data"]["path"]
        if hashlib.sha256(data.read_bytes()).hexdigest() != quick["data"]["sha256"]:
            raise ValueError("Quick match initialization texture data changed since verification")
        quick_summary = {key: quick[key] for key in ("functions", "calls_compared", "total_calls", "normal_layouts", "tag_layouts", "pack_restore_layouts", "cursor_cases", "readiness_reasons", "destination_counts", "boundary_effects_compared", "stateful_steps", "malformed_cases_rejected", "original_construction_cases", "native_demo_verified")}
        selection = json.loads((ROOT / "build/pc/quick-selection-verification.json").read_text(encoding="utf-8"))
        if selection.get("status") != "passed" or selection.get("dol_sha1") != dol.sha1 or selection.get("executable_sha256") != native_sha256:
            raise ValueError("Native Quick selection report is stale; run verify_quick_selection.py")
        for relative, expected in selection["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native Quick selection report is stale for {relative}")
        data = ROOT / "game/assets/files" / selection["data"]["path"]
        if hashlib.sha256(data.read_bytes()).hexdigest() != selection["data"]["sha256"]:
            raise ValueError("Quick selection initialization texture data changed since verification")
        selection_summary = {key: selection[key] for key in ("functions", "calls_compared", "total_calls", "control_count", "marker_cases", "disconnect_cases", "destination_counts", "boundary_effects_compared", "stateful_steps", "malformed_cases_rejected")}
        widgets = json.loads((ROOT / "build/pc/quick-widget-verification.json").read_text(encoding="utf-8"))
        if widgets.get("status") != "passed" or widgets.get("dol_sha1") != dol.sha1 or widgets.get("executable_sha256") != native_sha256:
            raise ValueError("Native Quick widget report is stale; run verify_quick_widgets.py")
        for relative, expected in widgets["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native Quick widget report is stale for {relative}")
        data = ROOT / "game/assets/files" / widgets["data"]["path"]
        if hashlib.sha256(data.read_bytes()).hexdigest() != widgets["data"]["sha256"]:
            raise ValueError("Quick team-image textures changed since verification")
        widget_summary = {key: widgets[key] for key in ("functions", "calls_compared", "total_calls", "destination_counts", "boundary_effects_compared", "stateful_steps", "pending_handler_calls", "malformed_cases_rejected")}
        characters = json.loads((ROOT / "build/pc/quick-character-verification.json").read_text(encoding="utf-8"))
        if characters.get("status") != "passed" or characters.get("dol_sha1") != dol.sha1 or characters.get("executable_sha256") != native_sha256:
            raise ValueError("Native Quick character report is stale; run verify_quick_characters.py")
        for relative, expected in characters["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native Quick character report is stale for {relative}")
        data = ROOT / "game/assets/files" / characters["data"]["path"]
        if hashlib.sha256(data.read_bytes()).hexdigest() != characters["data"]["sha256"]:
            raise ValueError("Quick costume texture data changed since verification")
        character_summary = {key: characters[key] for key in ("functions", "calls_compared", "total_calls", "boundary_effects_compared", "stateful_steps", "unlock_masks", "costume_sprites_per_control", "destination_counts", "sound_counts", "malformed_or_unreachable_cases_rejected")}
        frames = json.loads((ROOT / "build/pc/quick-frame-verification.json").read_text(encoding="utf-8"))
        if frames.get("status") != "passed" or frames.get("dol_sha1") != dol.sha1 or frames.get("executable_sha256") != native_sha256:
            raise ValueError("Native Quick frame report is stale; run verify_quick_frames.py")
        for relative, expected in frames["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native Quick frame report is stale for {relative}")
        data = ROOT / "game/assets/files" / frames["data"]["path"]
        if hashlib.sha256(data.read_bytes()).hexdigest() != frames["data"]["sha256"]:
            raise ValueError("Quick frame texture data changed since verification")
        frame_summary = {key: frames[key] for key in ("functions", "calls_compared", "total_calls", "boundary_effects_compared", "effect_counts", "destination_counts", "stateful_steps", "malformed_cases_rejected", "control_count", "sparkle_controls", "rng_words_compared", "sine_domain")}
        screen = json.loads((ROOT / "build/pc/quick-screen-verification.json").read_text(encoding="utf-8"))
        if screen.get("status") != "passed" or screen.get("dol_sha1") != dol.sha1 or screen.get("executable_sha256") != native_sha256:
            raise ValueError("Native Quick screen report is stale; run verify_quick_screen.py")
        for relative, expected in screen["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native Quick screen report is stale for {relative}")
        data = ROOT / "game/assets/files" / screen["data"]["path"]
        if hashlib.sha256(data.read_bytes()).hexdigest() != screen["data"]["sha256"]:
            raise ValueError("Quick screen state changed since verification")
        level_data = ROOT / "game/assets/files" / screen["level_data"]["path"]
        if hashlib.sha256(level_data.read_bytes()).hexdigest() != screen["level_data"]["sha256"]:
            raise ValueError("Arena unlock data changed since verification")
        level_art_data = ROOT / "game/assets/files" / screen["level_art_data"]["path"]
        if hashlib.sha256(level_art_data.read_bytes()).hexdigest() != screen["level_art_data"]["sha256"]:
            raise ValueError("Arena artwork changed since verification")
        kitchen_data = ROOT / "game/assets/files" / screen["kitchen_data"]["path"]
        if hashlib.sha256(kitchen_data.read_bytes()).hexdigest() != screen["kitchen_data"]["sha256"]:
            raise ValueError("Kitchen export changed since verification")
        screen_summary = {key: screen[key] for key in ("window_verified", "buffered_repaint_verified", "resize_redraws", "languages_rendered", "idle_frames", "checks", "scope")}
        levels = json.loads((ROOT / "build/pc/level-selection-verification.json").read_text(encoding="utf-8"))
        if levels.get("status") != "passed" or levels.get("dol_sha1") != dol.sha1 or levels.get("executable_sha256") != native_sha256:
            raise ValueError("Native level-selection report is stale; run verify_level_selection.py")
        for relative, expected in levels["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native level-selection report is stale for {relative}")
        level_summary = {key: levels[key] for key in ("functions", "calls_compared", "total_calls", "unlock_masks", "packed_roster_cases", "stateful_steps", "destination_counts", "malformed_or_nonterminating_cases_rejected", "scope")}
        level_art = json.loads((ROOT / "build/pc/level-art-verification.json").read_text(encoding="utf-8"))
        if level_art.get("status") != "passed" or level_art.get("dol_sha1") != dol.sha1 or level_art.get("executable_sha256") != native_sha256:
            raise ValueError("Native level artwork report is stale; run verify_level_art.py")
        for relative, expected in level_art["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native level artwork report is stale for {relative}")
        for relative, expected in level_art["assets"].items():
            if hashlib.sha256((ROOT / "game/assets/files" / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native level artwork asset is stale: {relative}")
        level_art_summary = {key: level_art[key] for key in ("texture_count", "mesh_count", "triangle_count", "pixels_compared", "cards_rendered", "malformed_assets_rejected", "scope")}
        kitchen = json.loads((ROOT / "build/pc/kitchen-verification.json").read_text(encoding="utf-8"))
        if kitchen.get("status") != "passed" or kitchen.get("dol_sha1") != dol.sha1 or kitchen.get("executable_sha256") != native_sha256:
            raise ValueError("Native kitchen report is stale; run verify_kitchen.py")
        for relative, expected in kitchen["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native kitchen report is stale for {relative}")
        for relative, expected in kitchen["assets"].items():
            if hashlib.sha256((ROOT / "game/assets/files" / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native kitchen asset is stale: {relative}")
        kitchen_summary = {key: kitchen[key] for key in ("mesh_count", "texture_count", "triangles", "pixels_compared", "camera_views", "renderer_checks", "window_verified", "resize_redraws", "scope")}
        models = json.loads((ROOT / "build/pc/character-model-verification.json").read_text(encoding="utf-8"))
        if models.get("status") != "passed" or models.get("dol_sha1") != dol.sha1 or models.get("executable_sha256") != native_sha256:
            raise ValueError("Native character-model report is stale; run verify_character_models.py")
        for relative, expected in models["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native character-model report is stale for {relative}")
        for relative, expected in models["assets"].items():
            if hashlib.sha256((ROOT / "game/assets/files" / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native character-model asset is stale: {relative}")
        model_summary = {key: models[key] for key in ("characters", "skin_vertices_compared", "pixels_compared", "malformed_assets_rejected", "scope")}
        idle = json.loads((ROOT / "build/pc/idle-animation-verification.json").read_text(encoding="utf-8"))
        if idle.get("status") != "passed" or idle.get("dol_sha1") != dol.sha1 or idle.get("executable_sha256") != native_sha256:
            raise ValueError("Native idle-animation report is stale; run verify_idle_animation.py")
        for relative, expected in idle["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native idle-animation report is stale for {relative}")
        for relative, expected in idle["assets"].items():
            if hashlib.sha256((ROOT / "game/assets/files" / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native idle-animation asset is stale: {relative}")
        idle_summary = {key: idle[key] for key in ("characters", "pose_cases", "skin_vertices_compared", "max_position_error", "benchmark", "scope")}
        animations = json.loads((ROOT / "build/pc/character-animation-verification.json").read_text(encoding="utf-8"))
        if animations.get("status") != "passed" or animations.get("dol_sha1") != dol.sha1 or animations.get("executable_sha256") != native_sha256:
            raise ValueError("Native character-animation report is stale; run verify_character_animations.py")
        for relative, expected in animations["source_sha256"].items():
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native character-animation report is stale for {relative}")
        for relative, expected in animations["assets"].items():
            if hashlib.sha256((ROOT / "game/assets/files" / relative).read_bytes()).hexdigest() != expected:
                raise ValueError(f"Native character-animation asset is stale: {relative}")
        animations_summary = {key: animations[key] for key in ("clips", "pose_cases", "joint_matrices_compared", "skin_vertices_compared", "max_position_error", "controls", "scope")}
        from check_verified_report import current_report
        motion_path = ROOT / "build/pc/player-motion-verification.json"
        if not current_report(motion_path, ROOT / "build/pc/wotw_core.exe"):
            raise ValueError("Native player-motion report is missing or stale; run verify_player_motion.py")
        motion = json.loads(motion_path.read_text(encoding="utf-8"))
        motion_summary = {key: motion[key] for key in ("transition_cases", "speed_cases", "clock_cases", "max_clock_error", "characters", "control_checks", "window_verified", "malformed_cases_rejected", "scope")}
        jump_path = ROOT / "build/pc/player-jump-verification.json"
        if not current_report(jump_path, ROOT / "build/pc/wotw_core.exe"):
            raise ValueError("Native player-jump report is missing or stale; run verify_player_jump.py")
        jump = json.loads(jump_path.read_text(encoding="utf-8"))
        jump_summary = {key: jump[key] for key in ("transition_cases", "vertical_cases", "max_vertical_error", "control_checks", "window_verified", "scope")}
        belly_path = ROOT / "build/pc/player-belly-verification.json"
        if not current_report(belly_path, ROOT / "build/pc/wotw_core.exe"):
            raise ValueError("Native player-belly report is missing or stale; run verify_player_belly.py")
        belly = json.loads(belly_path.read_text(encoding="utf-8"))
        belly_summary = {key: belly[key] for key in ("transition_cases", "latch_cases", "second_jump_gate_cases", "attack_window_cases", "vertical_cases", "max_vertical_error", "control_checks", "window_verified", "scope")}
        punch_path = ROOT / "build/pc/player-punch-verification.json"
        if not current_report(punch_path, ROOT / "build/pc/wotw_core.exe"):
            raise ValueError("Native player-punch report is missing or stale; run verify_player_punch.py")
        punch = json.loads(punch_path.read_text(encoding="utf-8"))
        punch_summary = {key:punch[key] for key in ("transition_cases", "lock_reset_cases", "clock_cases", "control_checks", "window_verified", "scope")}
        berserk_path = ROOT / "build/pc/player-berserk-verification.json"
        if not current_report(berserk_path, ROOT / "build/pc/wotw_core.exe"):
            raise ValueError("Native berserk report is missing or stale; run verify_player_berserk.py")
        berserk = json.loads(berserk_path.read_text(encoding="utf-8"))
        berserk_summary = {key:berserk[key] for key in ("activation_cases", "score_cases", "timer_cases", "effect_delay_cases", "clock_cases", "control_checks", "window_verified", "scope")}
        hud_path = ROOT / "build/pc/battle-hud-verification.json"
        if not current_report(hud_path, ROOT / "build/pc/wotw_core.exe"):
            raise ValueError("Native battle HUD report is missing or stale; run verify_battle_hud.py")
        hud = json.loads(hud_path.read_text(encoding="utf-8"))
        hud_summary = {key:hud[key] for key in ("draw_cases", "maximum_coordinate_error", "texture_pixels", "integration", "scope")}
        arena_path = ROOT / "build/pc/all-arenas-verification.json"
        if not current_report(arena_path, ROOT / "build/pc/wotw_core.exe"):
            raise ValueError("Native all-arena report is missing or stale; run verify_all_arenas.py")
        arenas = json.loads(arena_path.read_text(encoding="utf-8"))
        arena_summary = {key:arenas[key] for key in ("arenas_verified", "integration_checks", "scope")}
    summary = {"status": "passed", "dol_sha1": dol.sha1, "suites": suites,
               "routines": sum(s["routines"] for s in suites.values()),
               "calls": sum(s["calls"] for s in suites.values()),
               "native_windows_calls": sum(s["native_windows_calls"] for s in suites.values()),
               "native_executable_sha256": native_sha256,
               "native_assets_inspected": asset_count,
               "native_textures": texture_summary,
               "native_font": font_summary,
               "native_frontend": frontend_summary,
               "native_menu_navigation": navigation_summary,
               "native_mode_menu": mode_summary,
               "native_options_menu": options_summary,
               "native_fight_settings": fight_summary,
               "native_audio_menu": audio_summary,
               "native_quick_match": quick_summary,
               "native_quick_selection": selection_summary,
               "native_quick_widgets": widget_summary,
               "native_quick_characters": character_summary,
               "native_quick_frames": frame_summary,
               "native_quick_screen": screen_summary,
               "native_level_selection": level_summary,
               "native_level_art": level_art_summary,
               "native_kitchen": kitchen_summary,
               "native_character_models": model_summary,
               "native_idle_animation": idle_summary,
               "native_character_animations": animations_summary,
               "native_player_motion": motion_summary,
               "native_player_jump": jump_summary,
               "native_player_belly": belly_summary,
               "native_player_punch": punch_summary,
               "native_player_berserk": berserk_summary,
               "native_battle_hud": hud_summary,
               "native_arenas": arena_summary,
               "limitation": "Isolated routines, textures, fonts, localization, frontend labels/panels/animation/footer, navigation, mode activation, Options root logic/rendering, Fight Settings and Audio entry/process/rendering, sound-manager volume setter, Quick match setup, selection controls, all widget input, native51-control frame walker, portrait/costume/sparkle updates and bounded original sine verified. Full shared RNG state compared. Legacy APIs retain earlier boundaries. Complete Quick selection rendering/entry, costume rendering consumer, large-argument sine reduction, save loading, instruction matching, original GPU sampling, hardware controller polling, original frontend fade transitions, other settings screens, audio playback, save persistence, rumble hardware, general font state beyond persisted icon sizes, geometry, gameplay and full game rebuild remain pending"}
    output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
