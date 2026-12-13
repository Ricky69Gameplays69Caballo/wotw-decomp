# Whole-game checkpoint 291 — Zero-target CR4/distance gate

Date: 2026-10-19  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Recovery increment

Recovered the zero-target gate in `func_8004AFAC` from `0x8004C178` through `0x8004C1BC`. The path clears the selected threshold when CR4.EQ is set, replaces the threshold with 200 for target class 7, compares the player's distance at `self+0x8C`, and writes the sentinel timer to `self+0x1C` only when distance is less than the effective threshold and the stack flag at `SP+0x78` is nonzero. It captures the post-class-comparison CR in `r27` for later continuation. Unordered float comparisons follow the DOL's `bge` behavior: NaN distance skips the sentinel store.

`tools/verify_player_combat_zero_target_distance_gate.py` passes **3,728 pristine-DOL comparisons**. It compares all 0x400 instance bytes, saved CR, final threshold in `f31`, and the exact C1BC continuation. Fixtures exercise signed class boundaries, CR values, threshold edges, NaNs/infinities, and randomized values.

Original-source relocatable build succeeds with 236 modules. Kitchen render verification passes 1,536 cases; full-game inventory refresh and 13-input reconciliation pass. This is path-level evidence and adds no routine or byte credit. Current reconciled inventory remains **1,487/2,385 routines**, **297,216/965,056 total code bytes**, **276,800/771,668 game-specific bytes (35.8703%)**, **543 assembly fallbacks / 462,904 bytes**, and **355 SDK/runtime routines / 172,972 bytes**. The full 10,312-byte `func_8004AFAC` remains an assembly fallback. The build is nonmatching; no boot/gameplay validation was performed.

## Evidence and build hashes

- Verification report: `build/research/player-combat-zero-target-distance-gate-verification.json` (SHA-256 `96984764488e4d0ea545b404908efbed5c97675d6a3a2b14e3e93c23752b99c2`)
- Candidate: `research/player_combat_zero_target_distance_gate.cpp` (SHA-256 `eab148b19b09bc9c0700ed696b2a315a563f7e3d59e80a9efe0ec62add284031`)
- Candidate linker: `research/player_combat_zero_target_distance_gate.ld` (SHA-256 `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`)
- Verifier: `tools/verify_player_combat_zero_target_distance_gate.py` (SHA-256 `c34c11c816ea483741499672ca709d78d1f18e6287f8e9cec73c540385ba4492`)
- Original build integration: `tools/build_original.py` (SHA-256 `ab69d63fc95db7026beb164600851e6c760213ef3aef126276efc9339c7d77fe`)
- Inventory integration: `tools/build_full_game_inventory.py` (SHA-256 `7530ab82ae08f2dbbcee88f9defa65e34097321395c11c0e82ac99122cee74fe`)
- Original-source bundle: `build/original-build/original_recovered_all.o` (SHA-256 `da0f48a20130cfacecba0aaf0fdd17050622d76aafcd45b62f4547f4c73cbc9b`)
- Original-source manifest: `build/original-build/original_build_manifest.json` (SHA-256 `a7644245a76246a207a2e4e0f5a1a8a814af2a6a58f095578cd5ef6d8cf3f1bf`)
- Full-game inventory JSON: `research/FULL_GAME_PROGRESS.json` (SHA-256 `afb0b78dcfb5a5350bb2f7459fd9505e829c98df8d3f2867abbb5e1c7329a66c`)
- Merged progress JSON: `research/MERGED_DECOMP_PROGRESS.json` (SHA-256 `3bdd22612bc990c30371d3ae649874af618b048f1815279ff67f8fbe84b6f736`)
- Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`).

## Changed paths relative to the baseline

- `research/player_combat_zero_target_distance_gate.cpp` and `.ld`
- `tools/verify_player_combat_zero_target_distance_gate.py`
- `tools/build_original.py`
- `tools/build_full_game_inventory.py`
- `build/research/player-combat-zero-target-distance-gate-verification.json` and candidate ELF/object
- `build/research/kitchen-render-verification.json` and candidate ELF/object
- `build/original-build/original_recovered_all.o` and `original_build_manifest.json`
- `research/FULL_GAME_PROGRESS.json` and `.md`
- `research/MERGED_DECOMP_PROGRESS.json` and `.md`
- `NEXT_STEPS.txt`
- `WORKSPACE_STATUS.txt`
- `research/WHOLE_GAME_CHECKPOINT_2026-10-19-291.md`

## Next work

Continue at `0x8004C1BC`, recovering target lookup and class-dependent routing through the next shared exit/dispatch. Then continue the rest of `func_8004AFAC` and broaden into battle lifecycle and arena special-event flows while retaining the original-game scope.
