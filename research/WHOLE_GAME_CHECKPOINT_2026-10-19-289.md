# Whole-game checkpoint 289 — Zero-target timer normalization

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered `func_8004AFAC`'s zero-target timer normalization at `0x8004C0A8–0x8004C0DC`. It stores -1 in the target-index field at `self+0x18`, clears the range at `self+0x34`, and subtracts `0x800F4B20 / FPS` from the countdown at `self+0x1C` when the countdown compares nonnegative. The path joins at `0x8004C0DC`.

`tools/verify_player_combat_zero_target_timer.py` passes **1,136 pristine-DOL comparisons**. It compares all 0x400 instance bytes and the exact join route. Fixtures cover FPS values 0, 1, 2, 30, 60, 255, and 0xFFFFFFFF; positive/negative boundaries; signed zero; subnormals; infinities; NaNs; and randomized float bit patterns.

The source is integrated into the original-source relocatable build, which succeeds with 234 modules. Kitchen render verification passes 1,536 cases, the full-game inventory refresh completes, and 13-input reconciliation passes. This is path-level evidence and adds no function or byte credit. Current reconciled inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `func_8004AFAC` remains a 10,312-byte assembly fallback overall. The build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Verification report: `build/research/player-combat-zero-target-timer-verification.json` (SHA-256 `03aafef6564757078bb6202506350557dc61bf982f60fc6b359fa82bc3ce23ef`)
- Candidate: `research/player_combat_zero_target_timer_path.cpp` (SHA-256 `2714d9569eb31aa2d1b765d5dfae965a8eb8d63d3cccf5a92a726f5561dd4f01`)
- Candidate linker: `research/player_combat_zero_target_timer_path.ld` (SHA-256 `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`)
- Verifier: `tools/verify_player_combat_zero_target_timer.py` (SHA-256 `3091efbeb0533fc3c0ff0ae1fe6a8c336cd24feaf0345fdd997e695e73ee78b8`)
- Original build integration: `tools/build_original.py` (SHA-256 `1f80c4b4660cadc91c93718a38ac7faf97dd14dce7d7623b4a08876f5eaaf8d7`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `7cabf88a1b7d61eac8df5355206112152357899da96be88a49610cd24e15e0f0`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `b2a01fc31889196fbd69094a20722b5de59efa4848ad09e0b59b2efe94d8a152`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `131746510ae8c3015c5bf08b9b465e67cbf5598afea4806b06bf928ea941b7b7`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `5fd3c908ffa65bcd3397ede6737f8bf4c9b2399596bae29e38f40d5396c390e2`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `ee91f18b5f489d030adf18ce24e5fab73e4f633542f5a21ad6b3e7c00dda584e`)
- Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`).

## Changed paths relative to the baseline

- `research/player_combat_zero_target_timer_path.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_timer.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/player-combat-zero-target-timer-verification.json` and candidate ELF/object
- `build/research/kitchen-render-verification.json` and candidate ELF/object
- `build/original-build/original_recovered_all.o` and `original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-289.md`

## Next work

Continue the zero-target path at `0x8004C0DC`, recovering the class-specific gates and their shared dispatch/exit behavior. Then continue the rest of `func_8004AFAC` and broaden into battle lifecycle and arena special-event flows while retaining the original-game scope.
