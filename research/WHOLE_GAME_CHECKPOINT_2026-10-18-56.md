# Whole-game decompilation checkpoint — 2026-10-18 distance baseline

## Verified recovery

Added readable candidate `Func8004AFACDistanceBaselinePath` for DOL path `0x8004B488-0x8004B4B8`, joining the `0x8004B4CC` continuation. It copies instance+`0x8C` to +`0x90` if the owner player-count byte is at most one, the stored player ID matches the selected ID, or the stored ID is zero; otherwise it preserves the previous baseline. The verifier passes 512 pristine-DOL cases across all 256 player-count values and randomized match/nonmatch/zero IDs and distance values.

All twelve `func_8004AFAC` path reports are current and pass 6,656 combined DOL comparisons. The normal branch is now continuously verified from `0x8004B018` through `0x8004B4B8` (including the `0x8004B4CC` join); the separate null-target early-return branch also passes. `func_8004AFAC` itself remains assembly-backed. Path evidence grants no full-function or byte credit, and the candidates are compiled research helpers rather than substitutions wired to the original call path.

## Build and inventory

`tools/build_original.py` succeeds with 112 modules as a relocatable object bundle, not a matching DOL. Inventory: 2,379 routines; 1,351 verified; 267,240 verified code bytes total; 246,824 game-specific bytes (31.99% of 771,668); 671 assembly fallbacks (491,020 bytes); 355 SDK/runtime routines (172,972 bytes). Reconciliation passes 13 inputs. No boot/play validation was run. Original DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; baseline manifest and DOL unchanged. Whole-game readable recovery and DOL matching remain incomplete.

## Incremental baseline diff

Modified `research/player_combat_paths.cpp` and `tools/build_full_game_inventory.py`; added `tools/verify_player_combat_distance_baseline.py`. Reran all twelve path verifiers against the final shared candidate source and refreshed `build/research/`, full/merged progress reports, and `build/original-build/`. Updated `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt`.

## Next work

Continue from `0x8004B4B8` through the distance comparison and target/output updates. Trace live floating-point and object state before constructing each path fixture. Then continue across the whole executable; do not treat the combat subsystem as the completion boundary.

## SHA-256 evidence

- `research/player_combat_paths.cpp`: `afa29ef1ed818aaa44a17a202e958491f0d50a3f717f39971d226c97528b1001`
- `research/player_combat_paths.ld`: `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`
- `tools/verify_player_combat_distance_baseline.py`: `e828519e8e9ea8234e7bdda52344c566bf96cabdf5bc44eca0b957bbf663299e`
- `tools/build_full_game_inventory.py`: `895b9294c922e373cf55f4d293e1b2848450207aafe5f6a94b5411a91e98be44`
- `research/FULL_GAME_PROGRESS.json`: `b21b31114f41999e5da3be9c486f2fd2be8348d8f72810b0be5c04eff6cde9f3`
- `research/MERGED_DECOMP_PROGRESS.json`: `90266188279e6e6121faaf3d8b3541f8e1d4e9a4048778feb0eb9902c854d92e`
- `build/research/player-combat-distance-baseline-path-verification.json`: `7374d6e070cd2d56c23aa9d845d5f455c3712610e85f1b7cc8dee3bd7f418dca`
- `build/original-build/original_build_manifest.json`: `41e47592e5ac7942c73cc294526d0c58d6a46bbff1ea83d2a3d4dd1f16a1a8db`
