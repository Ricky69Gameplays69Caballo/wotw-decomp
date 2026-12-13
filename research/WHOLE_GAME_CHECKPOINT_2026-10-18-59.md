# Whole-game decompilation checkpoint — 2026-10-18 target-query preparation

## Verified recovery

Added candidate `Func8004AFACTargetQueryPreparePath` for the pre-call slice `0x8004B568-0x8004B59C`. It copies the selected target position to the function's stack vector and computes the owner/context scalar sum into the original live FPR30 value. The verifier compares the stack vector, single-precision FPR30 result, and pre-call r3/r4 values over 512 DOL cases with randomized and IEEE-754 edge inputs. The `func_8004AE64` call at `0x8004B59C` and its behavior are explicitly outside this claim.

All sixteen current `func_8004AFAC` path reports pass 8,704 combined comparisons. Normal-path evidence is contiguous from `0x8004B018` through the pre-call boundary at `0x8004B59C`; the separate no-target branch remains verified. The parent function is still assembly-backed. Path candidates add no full-function or byte coverage and are included as research helpers in the relocatable bundle, not wired to replace the parent's assembly path.

## Build and inventory

`tools/build_original.py` succeeds with 112 modules as a relocatable object bundle, not a matching DOL. Inventory remains 2,379 routines; 1,351 verified; 267,240 total verified code bytes; 246,824 game-specific bytes (31.99% of 771,668); 671 assembly fallbacks (491,020 bytes); and 355 SDK/runtime routines (172,972 bytes). Reconciliation passes 13 inputs. No boot/play validation was performed. DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; baseline manifest and DOL unchanged. Full readable recovery and matching-DOL work remain incomplete.

## Incremental baseline diff

Modified `research/player_combat_paths.cpp` and `tools/build_full_game_inventory.py`; added `tools/verify_player_combat_target_query_prepare.py`. Reran all sixteen path verifiers after the shared-source update and refreshed `build/research/`, full/merged progress reports, and `build/original-build/`. Updated `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt`.

## Next work

Trace and recover the `func_8004AE64` call / return path beginning at `0x8004B59C`, then continue the subsequent target-state thresholds and output updates. Keep the broader whole-game subsystem and original binary-layout backlog active.

## SHA-256 evidence

- `research/player_combat_paths.cpp`: `f6b029f6963ca9788d6b5c262d6598bdedcc958c06fb53805e4123a2851ee786`
- `research/player_combat_paths.ld`: `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`
- `tools/verify_player_combat_target_query_prepare.py`: `b6a42fc281050c4de47c715782e144645f6baed24d68232705b026ee6aa594c4`
- `tools/build_full_game_inventory.py`: `280c6f03ab5465c1809ccb9d61cf383e9ba095f42734ae6df1e3210d4525a409`
- `research/FULL_GAME_PROGRESS.json`: `90652c02f50c5fedf08b2b9b19cd46b4ec3f9a678c8c9c4e3f7c717188f14b9a`
- `research/MERGED_DECOMP_PROGRESS.json`: `90266188279e6e6121faaf3d8b3541f8e1d4e9a4048778feb0eb9902c854d92e`
- `build/research/player-combat-target-query-prepare-path-verification.json`: `9d728f5204833de8857ad14b08c768fbeaaf1be5d97c2a2ba4a00c50855193e7`
- `build/original-build/original_build_manifest.json`: `31d3699f8bafeb3b0dd34b38ec8ad487b4f829eac3f40648da43fa2a47a11cd6`
