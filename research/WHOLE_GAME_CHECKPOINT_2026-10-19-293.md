# Whole-game checkpoint 293 — Zero-target action and class routes

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increments

Recovered the countdown and saved-CR route gate at `0x8004C1EC`. It routes nonnegative or unordered countdown values to C418; negative values use target class plus CR snapshots to select C224, C2DC, or C418. `tools/verify_player_combat_zero_target_continuation_gate.py` passes **5,798 pristine-DOL cases** across signed classes, representative CR values, timer boundaries, NaNs, infinities, and randomized fixtures.

Recovered the zero-target invulnerability/action path at `0x8004C224`. It calls the independently verified `IsPlayerInvulnerable__11CPlayerAnimb` helper, stores the sentinel at `self+0x20`, and either continues at C2BC or decrements the action timer by an FPS-scaled step, sets `r29` bit `0x4000`, and exits at C418. `tools/verify_player_combat_zero_target_invulnerability.py` passes **2,408 pristine-DOL cases**, comparing the full player instance, helper result, `r28`/`r29`, and route.

Recovered the class 2–4 timer/distance gate at `0x8004C2DC`. It stores the timer sentinel at `self+0x0C`, optionally decrements `self+0x20`, then checks the 30-unit distance boundary and stack flag. It either sets `r29` bit `0x4000` and exits at C418 or continues at C378. `tools/verify_player_combat_zero_target_class_timer_gate.py` passes **3,896 pristine-DOL cases**, comparing the full player instance, `r28`/`r29`, and exact route.

Original-source relocatable build succeeds with 240 modules. Kitchen render verification passes 1,536 cases; full-game inventory refresh and 13-input reconciliation pass. These are path-level claims and add no routine or byte credit. Current reconciled inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. `func_8004AFAC` remains an assembly fallback overall. The build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Continuation-gate report: `build/research/player-combat-zero-target-continuation-gate-verification.json` (SHA-256 `f6a6428df0d8c4821c37ed95e2a9b9ac0e586957cc395c0df3ce489bb585a7f3`)
- Continuation-gate candidate: `research/player_combat_zero_target_continuation_gate.cpp` (SHA-256 `426bde3c75df9600b1ae5984f9b5a1c59415d67fdb40737449f301557c117957`)
- Continuation-gate verifier: `tools/verify_player_combat_zero_target_continuation_gate.py` (SHA-256 `8668a7d3487b6ca7cff5c86174cfb999aa146967b2d347055eec5b5073f5e807`)
- Invulnerability report: `build/research/player-combat-zero-target-invulnerability-verification.json` (SHA-256 `750a19058f08d167b503a2b30dd124fce86d55b20ee05977300c45816fceb45a`)
- Invulnerability candidate: `research/player_combat_zero_target_invulnerability_path.cpp` (SHA-256 `d058416d2292847ac2294f92c2880a9da00b0c34e3a8f7904afc8863f8e99ae0`)
- Invulnerability verifier: `tools/verify_player_combat_zero_target_invulnerability.py` (SHA-256 `5d9e981e6f84e3e9412dfff03be19f59d5168a54723702adfc0d14cee0510da5`)
- Class timer-gate report: `build/research/player-combat-zero-target-class-timer-gate-verification.json` (SHA-256 `5e08884cd63edc7eb1f071c8c44b23196ed5528be84c83cde71ca1e58ae70339`)
- Class timer-gate candidate: `research/player_combat_zero_target_class_timer_gate.cpp` (SHA-256 `81ecede238a4cad2c9a776ac6a4b26bdcb3521d67d4b7c8dee26248fa2359aec`)
- Class timer-gate verifier: `tools/verify_player_combat_zero_target_class_timer_gate.py` (SHA-256 `b601ef96104f292a320363f37381f949daeb1cdfac30ce781848d375871047b6`)
- Original build integration: `tools/build_original.py` (SHA-256 `5a32b61d14d48737a6ff7b89a337c5ca9b4cc61f90d39e01fbffc50c7996c805`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `4abb198ee524c33cbab27fd68670597cf3f61506d5fef0df7e0e8b989cd58c71`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `656096ca2bdab14486940f4064f13cb1f5a2d4467b00d79f4294f92aa244095c`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `afa7651ade60f075e6dab358c45de72242a72bbd3e82310c683616a06b52ea7d`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `16e06510e3f444368fb46dc9d66b365d397ed5c019d026dff58b82c60ae9bfb7`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `024002016ceacb7a24f63e8ba935d33213a5728dc51992615026dc4ec1428275`)
- Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`).

## Changed paths relative to the baseline

- `research/player_combat_zero_target_continuation_gate.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_continuation_gate.py`
- `research/player_combat_zero_target_invulnerability_path.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_invulnerability.py`
- `research/player_combat_zero_target_class_timer_gate.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_class_timer_gate.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/` three candidate reports, ELFs, and objects
- `build/research/kitchen-render-verification.json` and candidate ELF/object
- `build/original-build/original_recovered_all.o` and `original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-293.md`

## Next work

Continue from `0x8004C378`, recovering the property-state/random roll, stored-counter handling, and `func_8004D7F4` continuation. Then continue the rest of `func_8004AFAC` and broaden into battle lifecycle and arena special-event flows while retaining the original-game scope.
