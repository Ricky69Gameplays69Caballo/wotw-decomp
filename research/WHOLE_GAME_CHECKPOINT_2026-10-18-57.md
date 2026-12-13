# Whole-game decompilation checkpoint — 2026-10-18 multi-player target distance

## Verified recovery

Added two readable candidate paths to `research/player_combat_paths.cpp`:

- `0x8004B4B8-0x8004B4CC`: computes and stores the distance from the owner position to the selected other-player position using original `MATHS_DistanceBetweenTwoPoints` (`0x80004404`) unchanged; 512 DOL differential cases.
- `0x8004B4CC-0x8004B4E4`: replaces the target vector's Y value with the original constant, executes `MATHS_VectorMagnitude` (`0x800037C0`) unchanged, and stores the result at instance+`0x94`; 512 cases including IEEE-754 edges/random patterns.

All fourteen current `func_8004AFAC` path reports pass 7,680 combined comparisons. Normal-branch path evidence is contiguous from `0x8004B018` through `0x8004B4E4`, with the conditional `0x8004B4CC` join captured. The null-target early return remains a separate verified path. The enclosing function remains assembly-backed; path evidence adds no whole-function or byte coverage. These candidates are compiled into the research relocatable bundle but have not replaced the original function in the call path.

## Build and inventory

The original-source relocatable build succeeds with 112 modules, not a matching DOL. Refreshed inventory: 2,379 routines; 1,351 verified; 267,240 verified code bytes; 246,824 game-specific bytes (31.99% of 771,668); 671 assembly fallbacks (491,020 bytes); and 355 SDK/runtime routines (172,972 bytes). Reconciliation passes 13 inputs. No boot/play validation was performed. DOL SHA-1 is `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; baseline manifest and DOL are unchanged. Whole-game readable recovery and matching-DOL work remain incomplete.

## Incremental baseline diff

Modified `research/player_combat_paths.cpp` and `tools/build_full_game_inventory.py`; added `tools/verify_player_combat_other_player_distance.py` and `tools/verify_player_combat_target_range_metric.py`. Reran all fourteen path verifiers against the final source; refreshed `build/research/`, full/merged inventory reports, and `build/original-build/`. Updated `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt`.

## Next work

Continue after `0x8004B4E4` through target-distance comparisons, movement, and output-position selection. Recover path state from preceding instructions and verify all affected outputs. Keep broad whole-executable systems and original DOL layout matching active in the backlog.

## SHA-256 evidence

- `research/player_combat_paths.cpp`: `7fc92def72fcb23aaf974baeefdd5d05a73d01a9e08aee372482efe1b2529efa`
- `research/player_combat_paths.ld`: `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`
- `tools/verify_player_combat_other_player_distance.py`: `da8fa52617f6d4ceeff11bca5542dc91dd7adc0c99463a956d4fddad268ee30c`
- `tools/verify_player_combat_target_range_metric.py`: `7f9ceff4e1489151f2a70ca0964b4625d076875ba165605ad1a288797f7342a1`
- `tools/build_full_game_inventory.py`: `cbc33f75e9451183e071f4cac29e059b9e6731a6ca2d2f96e122919daafc3a99`
- `research/FULL_GAME_PROGRESS.json`: `d0fd5b123b7b89c453933c25b9af9f6560b72db44b3fe70406a7b34f254d9342`
- `research/MERGED_DECOMP_PROGRESS.json`: `90266188279e6e6121faaf3d8b3541f8e1d4e9a4048778feb0eb9902c854d92e`
- `build/research/player-combat-other-player-distance-path-verification.json`: `1184b14bef6be853ecddabb7792e30d7e22c1f587e2a7c517750ce661eadd15a`
- `build/research/player-combat-target-range-metric-path-verification.json`: `0dd4884eb55566677646cf6a17eec25e7de9f266f72de702beca063dd99f1123`
- `build/original-build/original_build_manifest.json`: `1815cac8cd64f2a66c9f1b8bcab44550834d92f358a1a272aae1d528d32c5616`
