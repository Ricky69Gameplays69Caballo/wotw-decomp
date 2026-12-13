# Whole-game checkpoint 287 — Player-combat no-target timer

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the no-target timer continuation of `func_8004AFAC` from `0x8004BDBC`. If `r16` is nonzero, the path exits to `0x8004C418`. Otherwise it adds the FPS-scaled timer step to `self+0x2D4`, stores the result, and branches to `0x8004BE30` while below the expiry threshold. At or above the threshold, it sets bit `0x00080000` in `r29` and exits to `0x8004C418`. The BE30 join is shared by the actor-state branches.

`tools/verify_player_combat_no_target_timer.py` passes **2,430 pristine-DOL comparisons**. Fixtures include 256 pass-through cases, FPS/timer/threshold boundaries, and randomized values. The verifier compares the timer bytes, live `r28`/`r29`, and exact route. DOL conversion scratch words on the stack are excluded. The earlier no-target state/range path remains separately verified in 2,812 cases.

Added the candidate as a separate source module. The original-source relocatable build succeeds with 232 modules. Kitchen render verification passes 1,536 cases, the full-game inventory refresh completes, and 13-input reconciliation passes. The path is evidence for part of the still-unrecovered 10,312-byte `func_8004AFAC`; it adds no function or byte credit. Current reconciled inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The build remains nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Verification report: `build/research/player-combat-no-target-timer-verification.json` (SHA-256 `8cc5dc82ba3cdbaee4960693785cb87acc1d9c476c9ae743d136dbe794efbc13`)
- Candidate: `research/player_combat_no_target_timer_path.cpp` (SHA-256 `4f5faac1d3c3f63feeae8c1bfa5c24440c02a5576236216e284d1e23549088b7`)
- Candidate linker: `research/player_combat_no_target_timer_path.ld` (SHA-256 `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`)
- Verifier: `tools/verify_player_combat_no_target_timer.py` (SHA-256 `b64fad9e13152236742996e4dcbd07ff0ff5dff85bb22939ae1224006aa32690`)
- Original build integration: `tools/build_original.py` (SHA-256 `4c1497ab249832c324b1c6a81bdf54fd4e246bc5beec15ab39d3c84be7cf3b44`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `f7aa98cbf17b56a29ddf5af924c9457b1d8a610326ab90fca5afc0d5e4a7933f`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `1fa1b00d49cfb6229839733cff19af2cadf19bd9804773720474674b53f28c42`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `b9595522e46e65677787b27249d0991e281b1f155ea08f1971d6bd1863478322`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `ecd7e5c0ac10d46f3cdbe55b2abf4e5d79022a44e4998f398f09da769d494446`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `41b952a3f2a060ed44c5b3b3325f8575f2068408b0b46b7a037c35f72984d7fc`)
- Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`).

## Changed paths relative to the baseline

- `research/player_combat_no_target_timer_path.cpp`
- `research/player_combat_no_target_timer_path.ld`
- `tools/verify_player_combat_no_target_timer.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/player-combat-no-target-timer-verification.json` and candidate ELF/object
- `build/research/kitchen-render-verification.json` and candidate ELF/object
- `build/original-build/original_recovered_all.o`
- `build/original-build/original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-287.md`

## Next work

Continue `func_8004AFAC` through the actor-state join at `0x8004BE30` and stored-target routing/internal dispatch through `0x8004D7D0`. Then broaden into battle lifecycle and arena special-event flows while retaining the original-game-only scope.
