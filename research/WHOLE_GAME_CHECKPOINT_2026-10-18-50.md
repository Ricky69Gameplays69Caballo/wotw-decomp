# Whole-game decompilation checkpoint — 2026-10-18 player target paths

## Recovery increment

Extended `func_8004AFAC` with three additional readable C++ path candidates in `research/player_combat_paths.cpp`, building on the previously recovered early no-target return:

- `Func8004AFACStateInitAndTimerPath`, DOL `0x8004B018-0x8004B138`: latches the type-2 target state as a 32-bit word at `instance+0xAC` and decays positive horizontal/vertical timers by one frame at the current FPS. Its 512 comparisons include signed zero, negatives, subnormals, infinities, NaNs, and randomized float bit patterns.
- `Func8004AFACEnvironmentTargetEligibilityPath`, DOL `0x8004B138-0x8004B19C`: handles the `0xC7` accepted and `0x63` empty sentinels, checks the `instance+0x300` override, and reads the selected environment object's flag at `+0x7B`. It passes 768 comparisons across all byte indices and flag values 0, 1, 2, and 255.
- `Func8004AFACMatchTargetLatchPath`, DOL `0x8004B19C-0x8004B208`: gates on match state, compares the owner threshold to half the instance speed, and checks the selected player state's flag bit. It passes 1,024 comparisons across enabled/disabled match state, float patterns and boundaries, four player indices, and flag values.

Together with the early no-target exit, the four hash-bound DOL reports pass 2,560 total path executions. They compare relevant instance/owner/target/game-state memory, latches and output state. The timer fixture exposed and corrected field width, NaN comparison semantics and a table offset. Path evidence remains separate from whole-function evidence: `func_8004AFAC` is still an assembly fallback and these paths receive zero routine or byte credit.

The inventory builder now checks DOL SHA-1 plus current source, verifier, linker and compiled ELF hashes before labeling path evidence verified. All four `func_8004AFAC` path entries are currently `verified_path_segment`.

## Build and whole-game status

`tools/build_original.py`, `tools/build_full_game_inventory.py`, and `tools/reconcile_decomp_progress.py` completed successfully. The original-source relocatable bundle contains 112 source modules, including `research/player_combat_paths.cpp`; it is not a matching DOL. The DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`. Inventory remains 2,379 functions; 1,351 verified, 267,240 total code bytes (246,824 game-specific bytes, 31.99% of the 771,668-byte game-specific denominator); 671 game assembly fallbacks totaling 491,020 bytes; and 355 SDK/runtime functions totaling 172,972 bytes. No boot/play validation was performed.

## Baseline diff for this increment

`BASELINE_MANIFEST.json` and `baserom.dol` were not edited. Relevant whole-workspace added files include `research/player_combat_paths.cpp`, `research/player_combat_paths.ld`, `tools/verify_player_combat_paths.py`, `tools/verify_player_combat_state_init.py`, `tools/verify_player_combat_environment_target.py`, and `tools/verify_player_combat_match_target.py`. `tools/build_original.py` includes the candidate module; `tools/build_full_game_inventory.py` integrates the new path rows and rejects stale path reports. Refreshed evidence is in `build/research/player-combat-{null-target,state-init,environment-target,match-target}-path-verification.json`; build outputs are under `build/original-build/`. The updated whole-game and merged progress reports, `WORKSPACE_STATUS.txt`, and `NEXT_STEPS.txt` carry the refreshed status.

SHA-256:

- `research/player_combat_paths.cpp`: `637f2ff2f26c88536f99c48303639e343fe033a8feaabc3865148ac7a61c7565`
- `tools/verify_player_combat_state_init.py`: `f8af0120cc476694f27f7b360608464973af304b9ba9b45bb1a43374d7e9a2a7`
- `tools/verify_player_combat_environment_target.py`: `bba535e8e20ff7b2527730eeb674222fbd1861f69753b43563538278c1179491`
- `tools/verify_player_combat_match_target.py`: `011129378ee65a9cabe00b6baa135e31c1ed9ea09da1f73c718c13c8b8e1d044`
- `tools/build_full_game_inventory.py`: `cbbd3b23a0f89172212028047e8ef0c87e756d2aa25a0a4be6f21945061a731f`
- `build/research/player-combat-null-target-path-verification.json`: `682dfded85bfe3cc8aa30b4f949899941363669ed7ee368744cf0631d4b28136`
- `build/research/player-combat-state-init-path-verification.json`: `ec6d1f764650b4754a80e916bc44c9b3d96e101a4524b2be8804c8e7b41cf7e3`
- `build/research/player-combat-environment-target-path-verification.json`: `bc483dab4031334ab101571bbc3ba18745e95534f28d1c27611b9c0ddd36783d`
- `build/research/player-combat-match-target-path-verification.json`: `1d3286433b0cb6384c699bf0911990fe30377d7d5ed0babb82ff25a3f89c8d3d`

## Next work

Continue the normal branch from `0x8004B208` through the collision-target selection and output-position code in `func_8004AFAC`. Keep the entire executable goal active, including battle rules, arenas/events, frontend/audio/runtime, and original data/link layout. Refresh hash-bound reports, inventory and the original-source bundle after each substantive recovery.
