# Whole-game decompilation checkpoint — 2026-10-18 target retry state

## Verified recovery

Added candidate `Func8004AFACTargetRetryStatePath` for `0x8004B4E4-0x8004B568`. It applies the two selection flags, updates the retry counter, and when retries are exhausted resets the state and advances a signed-byte target step with the original `0x5F` threshold / `0x64` cap. It passes 512 pristine-DOL comparisons over all 32 low flag combinations and randomized flags, state words, signed counter boundaries/wrap, and byte-step thresholds.

All fifteen current `func_8004AFAC` path reports pass 8,192 combined comparisons. The normal path is covered continuously from `0x8004B018` through `0x8004B568`; the no-target early return remains a separate verified branch. The parent function remains assembly-backed. Path candidates do not receive full-function or byte coverage credit and have not replaced the original assembly call path.

## Build and inventory

`tools/build_original.py` succeeds with 112 modules as a relocatable object bundle, not a matching DOL. Refreshed inventory: 2,379 routines; 1,351 verified; 267,240 total verified code bytes; 246,824 game-specific bytes (31.99% of 771,668); 671 assembly fallbacks (491,020 bytes); 355 SDK/runtime routines (172,972 bytes). Reconciliation passes 13 inputs. No boot/play validation was performed. DOL SHA-1 remains `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`; baseline manifest and DOL unchanged. Whole-game readable recovery and matching-DOL work remain incomplete.

## Incremental baseline diff

Modified `research/player_combat_paths.cpp` and `tools/build_full_game_inventory.py`; added `tools/verify_player_combat_retry_state.py`. Reran all fifteen path verifiers after the final shared-source changes. Refreshed `build/research/`, full/merged progress reports, and `build/original-build/`. Updated `WORKSPACE_STATUS.txt` and `NEXT_STEPS.txt`.

## Next work

Continue from `0x8004B568` through target acquisition and position output; inspect the `func_8004AE64` callback inputs and subsequent owner/arena state gates. Continue across the whole-game backlog after each verified increment.

## SHA-256 evidence

- `research/player_combat_paths.cpp`: `210a24c25fb5722880198a5063bcfba9f570868965841f1f82d6ca34fe039198`
- `research/player_combat_paths.ld`: `d560bb356420a0b63a0aacbed56e64753c58b873aee6a9f56a7a8a8f8fc0022d`
- `tools/verify_player_combat_retry_state.py`: `8b79c28235f8c40d03dc772befbf55a592eb110fad5edeb39dfeadb1f694fac3`
- `tools/build_full_game_inventory.py`: `c0ba7c535321f05765644dff2bb21eff291c1e27c3a6acb36389dae4c83bb2a2`
- `research/FULL_GAME_PROGRESS.json`: `d0276181f9ddbbc42b1b22535543279dde5aa861867a305d8592a572b771e27b`
- `research/MERGED_DECOMP_PROGRESS.json`: `90266188279e6e6121faaf3d8b3541f8e1d4e9a4048778feb0eb9902c854d92e`
- `build/research/player-combat-retry-state-path-verification.json`: `6c8e5b93ba463ecd6c4a6d61fab0a2bb651819347de4c6b0e1f3924f13137654`
- `build/original-build/original_build_manifest.json`: `f6e55590d174af8bc994200ce94d80557e820938b7b3b73064c05d66ce6a2985`
