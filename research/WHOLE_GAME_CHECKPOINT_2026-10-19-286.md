# Whole-game checkpoint 286 — Player-combat no-target state path

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the no-target-state branch of `func_8004AFAC` from `0x8004BACC`. The C++ path checks the owner's state byte, resets target-search fields for state `0x63`, selects the category-specific range offset, and applies range, FPS/attack-range, and CR4 gates. It returns to the shared cooldown reset at `0x8004BCBC`, the no-target exit at `0x8004C418`, or the other actor-state continuation at `0x8004BDBC`.

`tools/verify_player_combat_no_target_state.py` passes **2,812 pristine-DOL comparisons**. Fixtures exhaust all 256 owner-state bytes and all 256 categories, then exercise range/FPS/CR4 boundary combinations and randomized values. The verifier compares the complete affected instance, frame output word, and exact route. DOL stack conversion temporaries are excluded because the candidate computes those values directly.

Added the path as a separate source module and registered hash-bound path evidence. This preserves the existing combat path reports that share `research/player_combat_paths.cpp`. The 231-module original-source relocatable build succeeds. Kitchen render verification passes 1,536 cases; inventory refresh and 13-input reconciliation pass. The full 10,312-byte `func_8004AFAC` remains an assembly fallback, so this path adds no routine or byte credit. Inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The build remains nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Verification report: `build/research/player-combat-no-target-state-verification.json` (SHA-256 `f400c8918b909320b4e1b92da492f939157a3784040f616f7b49aad7e4dcf80f`)
- Candidate: `research/player_combat_no_target_state_path.cpp` (SHA-256 `816f95b982d6267b56214832cd9800837ee71d8bf6cd76afa8f06977859ce290`)
- Candidate linker: `research/player_combat_no_target_state_path.ld` (SHA-256 `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`)
- Verifier: `tools/verify_player_combat_no_target_state.py` (SHA-256 `361efb05ad339e70b4ec31ed8b50f4fbf8d1f481538867214c3dff982c33d174`)
- Original build integration: `tools/build_original.py` (SHA-256 `13e013a64119b24fcfd73c0c90c129565bae4be3009b362f7524b759eba0a463`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `375994dd9887ccae30370077cbc553e85925ca4ca8a0d71fcac8ede8bf8c2c8b`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `eca1d0371c65aae60c365a968a0116c7d63a7819b5e60a5a95f61a71d258e0ac`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `2cb7e80e91302aa99ea3c8c42d6d8523a2c0b6631d0709fa6dde6a53235893bb`)
- Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`).

## Changed paths relative to the baseline

- `research/player_combat_no_target_state_path.cpp`
- `research/player_combat_no_target_state_path.ld`
- `tools/verify_player_combat_no_target_state.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/player-combat-no-target-state-verification.json` and candidate ELF/object
- `build/research/kitchen-render-verification.json` and candidate ELF/object
- `build/original-build/original_recovered_all.o`
- `build/original-build/original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-286.md`

## Next work

Continue `func_8004AFAC` through the shared stored-target routing and internal dispatch, especially the remaining region from `0x8004BDAC` through `0x8004D7D0`. Then broaden into battle lifecycle and arena special-event flows while retaining the original-game-only scope.
