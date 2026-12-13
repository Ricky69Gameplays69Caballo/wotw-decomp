# Whole-game checkpoint 288 — Stored-target dispatch gates

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increments

Recovered the no-target timer continuation of `func_8004AFAC` from `0x8004BDBC`. The `r16 != 0` path exits to `0x8004C418`; otherwise the DOL adds the FPS-scaled timer step to `self+0x2D4`, then routes below threshold to `0x8004BE30` or at/above threshold to `0x8004C418`. Expiry sets bit `0x00080000` in `r29`. `tools/verify_player_combat_no_target_timer.py` passes **2,430 pristine-DOL comparisons**, comparing timer memory, `r28`/`r29`, and exact route.

Also recovered the non-C7 stored-target gate beginning at `0x8004BFE4`, scoped to a nonzero stored-target field. The DOL checks a global state byte, exits to `0x8004C418` for state 2, and otherwise reaches the shared `0x8004C090` dispatch join with the expected live register/FPR state. `tools/verify_player_combat_non_c7_dispatch_gate.py` passes **1,280 pristine-DOL comparisons**, exhausting all 256 global-state byte values and varying carried register values. The zero-target path beginning at `0x8004C010` is outside this claim.

Original-source relocatable build succeeds with 233 modules. Kitchen render verification passes 1,536 cases; full-game inventory refresh completes; 13-input reconciliation passes. Both additions are path-level evidence and add no routine or byte credit. Current reconciled inventory: **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The full 10,312-byte `func_8004AFAC` remains an assembly fallback. The build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Timer verification report: `build/research/player-combat-no-target-timer-verification.json` (SHA-256 `8cc5dc82ba3cdbaee4960693785cb87acc1d9c476c9ae743d136dbe794efbc13`)
- Timer candidate: `research/player_combat_no_target_timer_path.cpp` (SHA-256 `4f5faac1d3c3f63feeae8c1bfa5c24440c02a5576236216e284d1e23549088b7`)
- Timer verifier: `tools/verify_player_combat_no_target_timer.py` (SHA-256 `b64fad9e13152236742996e4dcbd07ff0ff5dff85bb22939ae1224006aa32690`)
- Non-C7 dispatch report: `build/research/player-combat-non-c7-dispatch-gate-verification.json` (SHA-256 `a95cb5bbf0c70c5e5c24491bbe6f0410c2c6aac6cf1802a3ba67a866d072d443`)
- Non-C7 candidate: `research/player_combat_non_c7_dispatch_gate.cpp` (SHA-256 `98b7275e2940b639914b01bc607e54fa47f6a345f3347f8ceeff00671f3f2594`)
- Non-C7 verifier: `tools/verify_player_combat_non_c7_dispatch_gate.py` (SHA-256 `31b916423872dda40f4babfe0d70878e5652bc3ea4338ba64fea472b5bd699d0`)
- Original build integration: `tools/build_original.py` (SHA-256 `ba3522d394eb85217788209803a1a6297a3e947c9ff771cdde98f2228fb32aff`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `aca76281071eda7bc1db462e2103e3666ce0012739dd3d765dc12d8b30b74d22`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `23d4e87c971cef7743dee30a6b00c16634023f2e5594a8c31a21317956e1a334`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `6412468405a6ac8fde74276f32d0092f7535bed61b5d5118ad4d69b1b57f4442`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `380eb3bf66da928febbd6b178f6104c91a104dc1e9c57d04840772a28012e54b`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `bb867d2904d841aeb118c47d5a2427f4d0cb9c5643d3d28909b6a11106d66013`)
- Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`).

## Changed paths relative to the baseline

- `research/player_combat_no_target_timer_path.cpp` and `.ld`
- `tools/verify_player_combat_no_target_timer.py`
- `research/player_combat_non_c7_dispatch_gate.cpp` and `.ld`
- `tools/verify_player_combat_non_c7_dispatch_gate.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/` timer and non-C7 reports, candidate ELFs, and objects
- `build/research/kitchen-render-verification.json` and candidate ELF/object
- `build/original-build/original_recovered_all.o` and `original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-288.md`

## Next work

Recover the zero-target branch from `0x8004C010`, including target-class lookup and its route into `func_8004D7F4` or the common exit. Continue across the rest of `func_8004AFAC`, then broaden into battle lifecycle and arena special-event flows while keeping the original-game scope.
