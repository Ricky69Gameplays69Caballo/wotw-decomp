"""Reproducible original PowerPC build harness using available LLVM/Zig toolchain."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def get_toolchain_paths():
    cfg_path = ROOT / "tools/local/research-config.json"
    if not cfg_path.exists():
        raise FileNotFoundError(f"Missing config at {cfg_path}")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    zig = Path(cfg["zig"])
    ld_lld = Path(cfg["ld_lld"])
    python = Path(cfg["python"])
    return zig, ld_lld, python

def build_original_suite(engine_only=False):
    zig, ld_lld, python = get_toolchain_paths()
    out_dir = ROOT / ("build/original-engine-build" if engine_only else "build/original-build")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "original_build_manifest.json").write_text(
        json.dumps({"status": "not_verified", "reason": "Build in progress or failed"}) + "\n",
        encoding="utf-8")
    report_file = out_dir / "original_build_manifest.json"
    # Never leave a previous success visible after compilation/link failure.
    report_file.write_text(json.dumps({"status": "not_verified", "reason": "Build in progress or incomplete"}, indent=2), encoding="utf-8")

    cache_global = ROOT / ("build/original-engine-zig-global-cache" if engine_only else "build/zig-global-cache")
    cache_local = ROOT / ("build/original-engine-zig-local-cache" if engine_only else "build/zig-local-cache")
    cache_global.mkdir(parents=True, exist_ok=True)
    cache_local.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["ZIG_GLOBAL_CACHE_DIR"] = str(cache_global)
    env["ZIG_LOCAL_CACHE_DIR"] = str(cache_local)

    sources = [
        ROOT / "research/event_candidates.cpp",
        ROOT / "research/rng_candidates.cpp",
        ROOT / "research/collision_candidates.cpp",
        ROOT / "research/asset_path_candidates.cpp",
        ROOT / "research/player_candidates.cpp",
        ROOT / "research/math_scene_candidates.cpp",
        ROOT / "research/renderer_pool_candidates.cpp",
        ROOT / "research/renderer_registry_candidates.cpp",
        ROOT / "research/renderer_clip_admission_path.cpp",
        ROOT / "research/renderer_object_classification_path.cpp",
        ROOT / "research/renderer_clip_add_candidates.cpp",
        ROOT / "research/renderer_clip_test_candidates.cpp",
        ROOT / "research/renderer_transform_candidates.cpp",
        ROOT / "research/renderer_partition_candidates.cpp",
        ROOT / "research/renderer_magic_guard_candidates.cpp",
        ROOT / "research/event_bank_loader_candidates.cpp",
        ROOT / "research/event_bank_resource_predicate_candidates.cpp",
        ROOT / "research/event_bank_animation_scale_candidates.cpp",
        ROOT / "research/event_bank_channel_update_candidates.cpp",
        ROOT / "research/event_float_range_candidates.cpp",
        ROOT / "research/event_bank_descriptor_apply_candidates.cpp",
        ROOT / "research/event_renderer_scale_candidates.cpp",
        ROOT / "research/event_renderer_channel_candidates.cpp",
        ROOT / "research/event_renderer_vector_candidates.cpp",
        ROOT / "research/event_renderer_metadata_candidates.cpp",
        ROOT / "research/func_800C5480_candidates.cpp",
        ROOT / "research/func_800C5504_candidates.cpp",
        ROOT / "research/func_800C5AEC_candidates.cpp",
        ROOT / "research/func_800C5BB0_candidates.cpp",
        ROOT / "research/func_800C5EA0_candidates.cpp",
        ROOT / "research/func_800C52F8_candidates.cpp",
        ROOT / "research/func_800C4FBC_candidates.cpp",
        ROOT / "research/func_800C4E58_candidates.cpp",
        ROOT / "research/func_800C5108_candidates.cpp",
        ROOT / "research/func_800C4B64_candidates.cpp",
        ROOT / "research/func_800C4790_candidates.cpp",
        ROOT / "research/func_800CCC90_candidates.cpp",
        ROOT / "research/func_800CCA64_candidates.cpp",
        ROOT / "research/func_800CCE48_candidates.cpp",
        ROOT / "research/func_800C4D5C_candidates.cpp",
        ROOT / "research/func_800C454C_candidates.cpp",
        ROOT / "research/func_800C3EE4_candidates.cpp",
        ROOT / "research/func_800C45F0_candidates.cpp",
        ROOT / "research/func_800C4414_candidates.cpp",
        ROOT / "research/func_800D04FC_candidates.cpp",
        ROOT / "research/func_800D05F8_candidates.cpp",
        ROOT / "research/func_800D0654_candidates.cpp",
        ROOT / "research/func_800D06B0_candidates.cpp",
        ROOT / "research/func_800D08F8_candidates.cpp",
        ROOT / "research/func_800D0774_candidates.cpp",
        ROOT / "research/func_800D0204_candidates.cpp",
        ROOT / "research/func_800CFDF8_candidates.cpp",
        ROOT / "research/func_800D00C8_candidates.cpp",
        ROOT / "research/func_800CFDB8_candidates.cpp",
        ROOT / "research/player_input_candidates.cpp",
        ROOT / "research/player_combat_paths.cpp",
        ROOT / "research/player_combat_no_target_state_path.cpp",
        ROOT / "research/player_combat_no_target_timer_path.cpp",
        ROOT / "research/player_combat_non_c7_dispatch_gate.cpp",
        ROOT / "research/player_combat_zero_target_timer_path.cpp",
        ROOT / "research/player_combat_zero_target_class_gate.cpp",
        ROOT / "research/player_combat_zero_target_distance_gate.cpp",
        ROOT / "research/player_combat_zero_target_bomb_lookup_path.cpp",
        ROOT / "research/player_combat_zero_target_continuation_gate.cpp",
        ROOT / "research/player_combat_zero_target_invulnerability_path.cpp",
        ROOT / "research/player_combat_zero_target_class_timer_gate.cpp",
        ROOT / "research/player_combat_zero_target_property_roll_path.cpp",
        ROOT / "research/player_combat_zero_target_d7f4_return_path.cpp",
        ROOT / "research/player_combat_zero_target_c418_stack_gate.cpp",
        ROOT / "research/player_combat_zero_target_c454_countdown_path.cpp",
        ROOT / "research/player_combat_zero_target_c4e0_nav_return_path.cpp",
        ROOT / "research/player_combat_zero_target_c558_route_flags.cpp",
        ROOT / "research/player_combat_zero_target_c5e0_waypoint_scans.cpp",
        ROOT / "research/player_combat_zero_target_c720_nearest_object_gate.cpp",
        ROOT / "research/player_combat_zero_target_c75c_random_state.cpp",
        ROOT / "research/player_combat_zero_target_c858_d7f4_gate.cpp",
        ROOT / "research/player_combat_zero_target_c898_route_gate.cpp",
        ROOT / "research/player_combat_zero_target_c8b4_sentinel_timer.cpp",
        ROOT / "research/player_combat_zero_target_cba0_timer_decay.cpp",
        ROOT / "research/player_combat_zero_target_ca30_reroll_gate.cpp",
        ROOT / "research/player_combat_zero_target_cc10_countdown_reroll.cpp",
        ROOT / "research/player_combat_zero_target_ccc8_status_flags.cpp",
        ROOT / "research/player_combat_zero_target_cd38_action_flags.cpp",
        ROOT / "research/player_combat_zero_target_cde8_stored_flag.cpp",
        ROOT / "research/player_combat_zero_target_ce3c_index_timer.cpp",
        ROOT / "research/player_combat_zero_target_cebc_countdown.cpp",
        ROOT / "research/player_combat_zero_target_d000_frand_scale.cpp",
        ROOT / "research/player_combat_zero_target_d0ec_countdown_switch.cpp",
        ROOT / "research/player_combat_zero_target_d1d8_countdown_bits.cpp",
        ROOT / "research/player_combat_zero_target_d258_query_flags.cpp",
        ROOT / "research/player_combat_zero_target_d320_special_bits.cpp",
        ROOT / "research/player_combat_zero_target_d378_magnitude_operands.cpp",
        ROOT / "research/whole_routine_candidates.cpp",
        ROOT / "research/player_attack_contact_path.cpp",
        ROOT / "research/player_attack_bypass_path.cpp",
        ROOT / "research/player_attack_socket_path.cpp",
        ROOT / "research/player_attack_socket_contact_path.cpp",
        ROOT / "research/player_attack_belly_path.cpp",
        ROOT / "research/player_attack_carry_dispatch_path.cpp",
        ROOT / "research/player_attack_contact_invulnerability_gate.cpp",
        ROOT / "research/kitchen_event_paths.cpp",
        ROOT / "research/kitchen_render_candidate.cpp",
        ROOT / "research/kitchen_thaw_players_path.cpp",
        ROOT / "research/kitchen_water_mesh_path.cpp",
        ROOT / "research/kitchen_geometry_counter_path.cpp",
        ROOT / "research/kitchen_idle_geometry_path.cpp",
        ROOT / "research/kitchen_idle_geometry_dispatch_path.cpp",
        ROOT / "research/kitchen_process_state_dispatch_path.cpp",
        ROOT / "research/kitchen_idle_countdown_transition.cpp",
        ROOT / "research/kitchen_countdown_expiry_path.cpp",
        ROOT / "research/kitchen_freeze_scale_path.cpp",
        ROOT / "research/kitchen_freeze_camera_transition_path.cpp",
        ROOT / "research/kitchen_freeze_delay_expiry_path.cpp",
        ROOT / "research/kitchen_freeze_rearm_path.cpp",
        ROOT / "research/kitchen_freeze_dispatch_path.cpp",
        ROOT / "research/kitchen_geometry_effect_path.cpp",
        ROOT / "research/kitchen_process_full_candidate.cpp",
        ROOT / "research/psr_geometry_lookup_candidate.cpp",
        ROOT / "research/psr_flush_transfer_queue_candidate.cpp",
        ROOT / "research/psr_renderer_cursor_advance_candidate.cpp",
        ROOT / "research/psr_renderer_cursor_parser_candidate.cpp",
        ROOT / "research/psr_renderer_record_decode_candidate.cpp",
        ROOT / "research/frontend_register_helpers.cpp",
        ROOT / "research/frontend_record_paths.cpp",
        ROOT / "research/frontend_candidates.cpp",
        ROOT / "research/frontend_misc_candidates.cpp",
        ROOT / "research/frontend_bootstrap_wrapper_candidates.cpp",
        ROOT / "research/audio_screen_call_wrapper_candidates.cpp",
        ROOT / "research/func_80069778_candidates.cpp",
        ROOT / "research/func_800CC820_candidates.cpp",
        ROOT / "research/func_800C43D4_candidates.cpp",
        ROOT / "research/func_800C9BD8_candidates.cpp",
        ROOT / "research/func_800CD000_candidates.cpp",
        ROOT / "research/func_800CCB84_candidates.cpp",
        ROOT / "research/func_800CB93C_candidates.cpp",
        ROOT / "research/func_800C84BC_candidates.cpp",
        ROOT / "research/func_800C45A4_candidates.cpp",
        ROOT / "research/func_800C94CC_candidates.cpp",
        ROOT / "research/func_800C951C_candidates.cpp",
        ROOT / "research/func_800C9574_candidates.cpp",
        ROOT / "research/func_800CA040_candidates.cpp",
        ROOT / "research/func_800C16A0_candidates.cpp",
        ROOT / "research/func_800C1734_candidates.cpp",
        ROOT / "research/func_800C51CC_candidates.cpp",
        ROOT / "research/audio_block_scan_candidates.cpp",
        ROOT / "research/audio_dma_candidates.cpp",
        ROOT / "research/audio_reader_dma_candidates.cpp",
        ROOT / "research/engine_candidates.cpp",
        ROOT / "research/engine_io_candidates.cpp",
        ROOT / "research/resource_reader_candidates.cpp",
        ROOT / "research/renderer_shadow_wrapper_candidates.cpp",
        ROOT / "research/renderer_thunks_candidates.cpp",
        ROOT / "research/startup_wrapper_candidates.cpp",
        ROOT / "research/bootstrap_candidates.cpp",
        ROOT / "research/technical_data_parser_candidates.cpp",
        ROOT / "research/app_event_candidates.cpp",
        ROOT / "research/app_heap_candidates.cpp",
        ROOT / "research/app_process_candidates.cpp",
        ROOT / "research/game_global_initialize_candidates.cpp",
        ROOT / "research/environment_candidates.cpp",
        ROOT / "research/environment_process_paths.cpp",
        ROOT / "research/environment_state4_path.cpp",
        ROOT / "research/environment_state9_path.cpp",
        ROOT / "research/environment_state10_11_path.cpp",
        ROOT / "research/environment_state8_13_path.cpp",
        ROOT / "research/environment_state5_nonbomb_path.cpp",
        ROOT / "research/environment_state5_bomb_timer_path.cpp",
        ROOT / "research/environment_state5_bomb_zero_effect.cpp",
        ROOT / "research/environment_state5_bomb_zero_no_players.cpp",
        ROOT / "research/environment_state5_bomb_zero_roster_scan.cpp",
        ROOT / "research/environment_state6_vector_offset.cpp",
        ROOT / "research/environment_state6_subtype2_collision_setup.cpp",
        ROOT / "research/environment_state6_no_collision_settle.cpp",
        ROOT / "research/environment_batch08_candidates.cpp",
        ROOT / "research/beach_event_candidates.cpp",
        ROOT / "research/audio_hw_candidates.cpp",
        ROOT / "research/audio_stream_helpers_candidates.cpp",
        ROOT / "research/audio_copy_adapter_candidates.cpp",
        ROOT / "research/audio_wrapper_candidates.cpp",
        ROOT / "research/si_wrapper_candidates.cpp",
        ROOT / "research/frontend_init_wrapper_candidates.cpp",
        ROOT / "research/math_float_bits_candidates.cpp",
        ROOT / "research/psmtx_identity.cpp",
        ROOT / "research/ui_fixed_parameter_wrappers.cpp",
        ROOT / "research/buffer_dispatch_wrappers.cpp",
        ROOT / "research/func_80028768_candidates.cpp",
        ROOT / "research/func_8007D298_candidates.cpp",
        ROOT / "research/func_80082E00_candidates.cpp",
        ROOT / "research/func_800B4D64_candidates.cpp",
        ROOT / "research/func_80082B58_candidates.cpp",
        ROOT / "research/func_800B9E08_candidates.cpp",
        ROOT / "research/func_800800F0_candidates.cpp",
        ROOT / "research/func_80082EA0_candidates.cpp",
        ROOT / "research/func_80082E44_candidates.cpp",
        ROOT / "research/func_80080620_candidates.cpp",
        ROOT / "research/memset_candidates.cpp",
        ROOT / "research/strcpy_candidates.cpp",
        ROOT / "research/strcat_candidates.cpp",
        ROOT / "research/func_80082C90_candidates.cpp",
        ROOT / "research/memcpy_candidates.cpp",
        ROOT / "research/func_80082EEC_candidates.cpp",
        ROOT / "research/func_80082908_candidates.cpp",
        ROOT / "research/strcmp_candidates.cpp",
        ROOT / "research/func_80082BC4_candidates.cpp",
        ROOT / "research/func_800871F4_candidates.cpp",
        ROOT / "research/func_80086BF0_candidates.cpp",
        ROOT / "research/func_80086A68_candidates.cpp",
        ROOT / "research/func_80086B28_candidates.cpp",
        ROOT / "research/main_guard_candidates.cpp",
        ROOT / "research/os_ps_init_candidates.cpp",
        ROOT / "research/cache_range_candidates.cpp",
        ROOT / "research/cvt_fp2unsigned_candidates.cpp",
        ROOT / "research/os_register_candidates.cpp",
        ROOT / "research/func_800C7790_candidates.cpp",
        ROOT / "research/func_800C7214_candidates.cpp",
        ROOT / "research/func_800C5354_candidates.cpp",
        ROOT / "research/func_800C2310_candidates.cpp",
        ROOT / "research/func_800BE468_candidates.cpp",
        ROOT / "research/func_800C0D28_candidates.cpp",
        ROOT / "research/func_800C0DE8_candidates.cpp",
        ROOT / "research/func_800C0DAC_candidates.cpp",
        ROOT / "research/func_800ACD74_candidates.cpp",
        ROOT / "research/func_800ACD40_candidates.cpp",
        ROOT / "research/func_800BF4C4_candidates.cpp",
        ROOT / "research/func_800C4CBC_candidates.cpp",
        ROOT / "research/func_800C87D8_candidates.cpp",
        ROOT / "research/func_800CA08C_candidates.cpp",
        ROOT / "research/func_800C9BA4_candidates.cpp",
        ROOT / "research/engine_handle_dispatch_candidates.cpp",
        ROOT / "research/func_800C5384_candidates.cpp",
        ROOT / "research/func_800C4F84_candidates.cpp",
        ROOT / "research/func_800C4C84_candidates.cpp",
        ROOT / "research/func_800C4470_candidates.cpp",
        ROOT / "research/func_800C4CF0_candidates.cpp",
        ROOT / "research/func_800C7110_candidates.cpp",
        ROOT / "research/func_800C603C_candidates.cpp",
        ROOT / "research/func_800C60C0_candidates.cpp",
        ROOT / "research/func_800C6274_candidates.cpp",
        ROOT / "research/func_800C6C00_candidates.cpp",
        ROOT / "research/func_800C6C5C_candidates.cpp",
        ROOT / "research/func_800C6CC0_candidates.cpp",
        ROOT / "research/func_800C6D68_candidates.cpp",
        ROOT / "research/func_800C6E38_candidates.cpp",
        ROOT / "research/func_800C6FF0_candidates.cpp",
        ROOT / "research/func_800CEB58_candidates.cpp",
        ROOT / "research/func_800CEB8C_candidates.cpp",
        ROOT / "research/func_800CDAD4_candidates.cpp",
        ROOT / "research/func_800CDB90_candidates.cpp",
        ROOT / "research/func_8008EAF0_candidates.cpp",
        ROOT / "research/func_8008F620_candidates.cpp",
        ROOT / "research/func_8008F668_candidates.cpp",
        ROOT / "research/EXIProbe_candidates.cpp",
        ROOT / "research/func_8008F8D8_candidates.cpp",
        ROOT / "research/func_8008FA98_candidates.cpp",
        ROOT / "research/func_8008F98C_candidates.cpp",
        ROOT / "research/EXISelect_candidates.cpp",
        ROOT / "research/EXIDeselect_candidates.cpp",
        ROOT / "research/EXIUnlock_candidates.cpp",
        ROOT / "research/EXIInit_candidates.cpp",
        ROOT / "research/func_800904E4_candidates.cpp",
        ROOT / "research/func_80090524_candidates.cpp",
        ROOT / "research/func_800908D4_candidates.cpp",
        ROOT / "research/func_80090A60_candidates.cpp",
        ROOT / "research/func_80090C1C_candidates.cpp",
        ROOT / "research/func_800C6EA4_candidates.cpp",
        ROOT / "research/func_800C70D0_candidates.cpp",
        ROOT / "research/func_800ACDA4_candidates.cpp",
    ]

    if engine_only:
        sources = [ROOT / "research/engine_candidates.cpp"]

    objects = []
    diagnostics = []
    source_hashes = {str(src.relative_to(ROOT)): hashlib.sha256(src.read_bytes()).hexdigest() for src in sources}

    def record_failure(reason):
        report_file.write_text(json.dumps({"status": "failed", "reason": reason,
            "source_sha256": source_hashes, "diagnostics": diagnostics}, indent=2), encoding="utf-8")

    for src in sources:
        obj = out_dir / (src.stem + ".o")
        cmd = [
            str(zig), "c++",
            "-target", "powerpc-freestanding-none",
            "-O2",
            "-ffreestanding",
            "-fno-exceptions",
            "-fno-rtti",
            "-fno-stack-protector",
            "-ffp-contract=off",
            "-fno-vectorize",
            "-fno-slp-vectorize",
            "-fno-pic",
            "-nostdlib",
            "-I", str(ROOT),
            "-I", str(ROOT / "include"),
            "-c", str(src),
            "-o", str(obj)
        ]
        if src.name == "player_candidates.cpp":
            # Five legacy renderer wrappers are retained for the standalone
            # gameplay harness. The integrated bundle uses engine_candidates'
            # typed implementations, verified against pristine renderer code.
            cmd.insert(2, "-DWOTW_ENGINE_MODULE=1")
            # Frontend candidates similarly own overlapping HUD entries.
            cmd.insert(2, "-DWOTW_FRONTEND_MODULE=1")
        if src.name == "collision_candidates.cpp":
            cmd.insert(2, "-DWOTW_ENVIRONMENT_MODULE=1")
        res = subprocess.run(cmd, env=env, capture_output=True, text=True)
        diagnostics.append({
            "source": str(src.relative_to(ROOT)),
            "command": cmd,
            "returncode": res.returncode,
            "stdout": res.stdout,
            "stderr": res.stderr,
        })
        if res.returncode != 0:
            record_failure("Compilation failed: " + str(src.relative_to(ROOT)))
            print(f"Failed to compile {src}:\n{res.stderr}", file=sys.stderr)
            sys.exit(1)
        objects.append(obj)

    # Link relocatable object collection
    linked_o = out_dir / ("original_recovered_engine.o" if engine_only else "original_recovered_all.o")
    response_file = out_dir / "original_link_objects.rsp"
    response_file.write_text("\n".join(f'"{obj}"' for obj in objects) + "\n", encoding="utf-8")
    link_cmd = [
        str(ld_lld),
        "-m", "elf32ppc",
        "-r",
        "@" + str(response_file),
        "-o", str(linked_o)
    ]
    res = subprocess.run(link_cmd, capture_output=True, text=True)
    diagnostics.append({
        "target": "relocatable_link",
        "command": link_cmd,
        "returncode": res.returncode,
        "stdout": res.stdout,
        "stderr": res.stderr,
    })
    if res.returncode != 0:
        record_failure("Relocatable link failed")
        print(f"Failed to link {linked_o}:\n{res.stderr}", file=sys.stderr)
        sys.exit(1)

    if source_hashes != {str(src.relative_to(ROOT)): hashlib.sha256(src.read_bytes()).hexdigest() for src in sources}:
        record_failure("Source changed during build; rerun against a stable snapshot")
        raise SystemExit("Source changed during build; rerun against a stable snapshot")

    # Compute hashes
    hashes = {}
    for obj in objects + [linked_o]:
        data = obj.read_bytes()
        hashes[obj.name] = {
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }

    report = {
        "status": "success",
        "scope": "engine_only" if engine_only else "all_recovered_modules",
        "toolchain": {
            "zig": str(zig),
            "ld_lld": str(ld_lld),
        },
        "artifacts": hashes,
        "source_sha256": source_hashes,
        "diagnostics": diagnostics,
    }
    report_file = out_dir / "original_build_manifest.json"
    report_file.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Original build successful! Wrote {linked_o} and {report_file}")
    return report

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine-only", action="store_true",
                        help="Build the isolated engine relocatable bundle; does not validate other modules")
    arguments = parser.parse_args()
    build_original_suite(engine_only=arguments.engine_only)

