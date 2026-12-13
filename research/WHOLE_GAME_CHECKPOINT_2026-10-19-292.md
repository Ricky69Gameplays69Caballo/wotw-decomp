# Whole-game checkpoint 292 — Zero-target property lookup and distance gate

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increments

Recovered the zero-target CR4/class/distance gate at `0x8004C178–0x8004C1BC`. It clears the selected threshold for CR4.EQ, overrides the threshold to 200 for target class 7, conditionally writes the countdown sentinel based on player distance and the stack flag, and saves the post-class-compare CR in `r27`. The verifier passes **3,728 pristine-DOL cases**, comparing all affected instance bytes, saved CR, final threshold, and route. It covers unordered floats, which follow the DOL's behavior and skip the timer write.

Also recovered the following property lookup and bomb-classifier caller at `0x8004C1BC–0x8004C1EC`. It reconstructs the object table address, calls the independently verified `IsObjectABomb` helper at `0x80031F18`, and sets the sentinel timer when the result is nonzero. `tools/verify_player_combat_zero_target_bomb_lookup.py` passes **1,856 pristine-DOL cases**, covering every arena byte with representative subtype values, all four classifier hit pairs and near misses, varied object indices, and randomized timer state. It compares the full affected player instance, helper result, and exact route.

Original-source relocatable build succeeds with 237 modules. Kitchen render verification passes 1,536 cases; inventory refresh and 13-input reconciliation pass. Both additions are path-level evidence and add no routine or byte credit. Current reconciled inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The full 10,312-byte `func_8004AFAC` remains an assembly fallback. The build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Distance-gate report: `build/research/player-combat-zero-target-distance-gate-verification.json` (SHA-256 `96984764488e4d0ea545b404908efbed5c97675d6a3a2b14e3e93c23752b99c2`)
- Distance-gate candidate: `research/player_combat_zero_target_distance_gate.cpp` (SHA-256 `eab148b19b09bc9c0700ed696b2a315a563f7e3d59e80a9efe0ec62add284031`)
- Distance-gate verifier: `tools/verify_player_combat_zero_target_distance_gate.py` (SHA-256 `c34c11c816ea483741499672ca709d78d1f18e6287f8e9cec73c540385ba4492`)
- Property-lookup report: `build/research/player-combat-zero-target-bomb-lookup-verification.json` (SHA-256 `6408e0c94912f61801dd504349e4523d660ef11624ad459c82985b03ab801aaf`)
- Property-lookup candidate: `research/player_combat_zero_target_bomb_lookup_path.cpp` (SHA-256 `3e094b59d358929c9dd3c398d9b2d85a57328899c7f16e2be30d1c25b240edd8`)
- Property-lookup linker: `research/player_combat_zero_target_bomb_lookup_path.ld` (SHA-256 `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`)
- Property-lookup verifier: `tools/verify_player_combat_zero_target_bomb_lookup.py` (SHA-256 `47aba1a08abbaca17b93db55608f104f5e1b995b0f07f0e0042019eeb9700e1f`)
- Original build integration: `tools/build_original.py` (SHA-256 `dc867c344369a32473695255b3bc2273f13433b0802b871c055260c7643a5337`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `32c8e568cd31d289b639305cc30ff00de89afc36c9d7c938e930ec6bdbf3b9f9`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `e8f3b885fc9eea268a5022d58ca745383285e60a135f4b9066194bb47604f458`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `7a2718f7a77cce5a1b9eb514196156dfd1ea7e99b44241e2df6ca18d1a0902bd`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `ea2af8f2dfdf567b5c5049a47d0e79895ff904cc7202481397b5c2e36d5d566d`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `e1d52d0b0ad777fcfcd9f5bf9654b3feb5bd734371a01c4dde281ea238919f9f`)
- Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`).

## Changed paths relative to the baseline

- `research/player_combat_zero_target_distance_gate.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_distance_gate.py`
- `research/player_combat_zero_target_bomb_lookup_path.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_bomb_lookup.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/` distance-gate and property-lookup reports/candidates
- `build/research/kitchen-render-verification.json` and candidate ELF/object
- `build/original-build/original_recovered_all.o` and `original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-292.md`

## Next work

Continue at `0x8004C1EC`, recovering the remaining zero-target countdown, class routing and `func_8004D7F4` dispatch paths through the common exits. Then continue the rest of `func_8004AFAC` and broaden into battle lifecycle and arena special-event flows while retaining the original-game scope.
