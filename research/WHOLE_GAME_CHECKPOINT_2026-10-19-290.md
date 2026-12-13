# Whole-game checkpoint 290 — Zero-target class threshold gate

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the class-specific threshold selection in `func_8004AFAC` from `0x8004C0DC` through the join at `0x8004C178`. Classes 0 and 1 calculate `75 - 10 * signedAngleIndex` and clamp the result to at least 15. Classes 2 through 4 select threshold 30 and clear the stack separation flag at `SP+0x78` when the absolute vertical delta between the current and desired target points exceeds 6.5. Other classes leave the threshold at zero for the following CR4/distance gate.

`tools/verify_player_combat_zero_target_class_gate.py` passes **5,898 pristine-DOL comparisons**. It exercises every class from -8 through 16, signed angle boundary values, exact vertical threshold edges, CR4 states, exceptional float values and randomized cases. It compares the selected `f31` threshold, stack flag and exact join. The following CR4, distance and target lookup logic is outside this path claim.

Original-source relocatable build succeeds with 235 modules. Kitchen render verification passes 1,536 cases; inventory refresh and 13-input reconciliation pass. This is path-level evidence and adds no routine or byte credit. Current reconciled inventory: **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The full 10,312-byte `func_8004AFAC` remains an assembly fallback. The build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Verification report: `build/research/player-combat-zero-target-class-gate-verification.json` (SHA-256 `16298f31203d15d97d025627094bc9d40497fb13d1a7bfed2b71b066d6a5e95a`)
- Candidate: `research/player_combat_zero_target_class_gate.cpp` (SHA-256 `50de0ca77490115f5b7a9dfd7b995db21f7df8d1df05d44d268c0edea26acd90`)
- Candidate linker: `research/player_combat_zero_target_class_gate.ld` (SHA-256 `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`)
- Verifier: `tools/verify_player_combat_zero_target_class_gate.py` (SHA-256 `7ee1190265f68a434c3864de56863004cdfcd8f76ba7161efe7a0a4fe849739d`)
- Original build integration: `tools/build_original.py` (SHA-256 `8b4c868bc94acf7ab3019692525be528a9af6cf399e4b992169d301e9d1b28d4`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `8b8281bbb050aa883b264bfb33976d72687ab8bd4ae849054bce1c229dd83d11`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `c940b6ee42c50290e21cf7d40d7e19abe29180f0b9eac6c9ef6cb9d1b61c3c7a`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `6d7b14b78ddd05ce612bf1261f55b3798c5b5b88ef3bd678fe8bf99fc2062544`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `47ad38fa56b53c763c1c758a2dc95aba04382a46988e1936313a08be427f07b5`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `b91d869fea64c15e06de17d7ff4ec24a8e29cde56e02a799ce59c12de93a2d94`)
- Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`).

## Changed paths relative to the baseline

- `research/player_combat_zero_target_class_gate.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_class_gate.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/player-combat-zero-target-class-gate-verification.json` and candidate ELF/object
- `build/research/kitchen-render-verification.json` and candidate ELF/object
- `build/original-build/original_recovered_all.o` and `original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-290.md`

## Next work

Continue at `0x8004C178`, recovering the CR4/distance gate and target lookup/dispatch through the next common exit. Then continue the rest of `func_8004AFAC` and broaden into battle lifecycle and arena special-event flows while retaining the original-game scope.
