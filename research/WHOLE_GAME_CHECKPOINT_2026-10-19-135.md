# Whole-game decompilation checkpoint — CEnvironment state-2 threshold-20 dispatch

## Recovery increment

Added `Func80031FBCState2Threshold20Path` to `research/environment_process_paths.cpp`. It covers one state-2 object at preincrement counter `0x13`, transitioning its counter to `0x14`, within the complete 50-slot loop. The subobject word at `+0x70` selects effect variant 5 for zero or 7 for nonzero. The recovered call passes effect context, type `0x27`, position `object+0x1B6C`, float `0.0`, zero/null arguments, and the selected variant to `CreateEffect`.

`tools/verify_environment_state2_threshold20_path.py` passes 456 full pristine-DOL routine comparisons. It tests each slot with zero and nonzero modes plus randomized fixtures. The verifier intercepts `CreateEffect` at entry, captures and compares GPR arguments `r3-r10` and `f1`, supplies a deterministic return, and resumes at LR. The service body is 30,280 bytes and remains outside this path claim. The five existing state paths were rerun after changing the candidate source and pass: 2,312, 1,618, 431, 1,018, and 1,586 cases. Combined six path checks: 7,421 cases.

The parent `func_80031FBC` still has incomplete states and arena branches; it remains assembly-backed. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Build and inventory

The updated candidate source is included in the original-source relocatable bundle. Build succeeds with 120 source modules and 121 artifacts; `original_recovered_all.o` SHA-256 is `cea52f3f320cf8ddb022db4dfcb8c49eaeb4f2de3f81d4697f54ae282ae49354`. This is not a matching DOL. Inventory lists six path-only entries with zero function/byte credit. Whole-function coverage remains 1,365/2,381 routines, 270,452/771,668 game-specific bytes (32.4020%), 661 assembly fallbacks/489,668 bytes, and 355 SDK/runtime routines/172,972 bytes. Inventory generation and 13-input reconciliation pass. No boot/play validation was performed.

Baseline manifest SHA-256 remains `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`.

## Evidence and changed paths

- `research/environment_process_paths.cpp` — SHA-256 `b671392c8b7be0ab5072d756d5cbe524f78e9002f75e2dccddd068dde35a17f2`
- `research/environment_process_paths.ld` — SHA-256 `f0409223e37a3b1a5df0a7690ce86ff18dd57c6791d00cb94c6f440f3e9b697e`
- `tools/verify_environment_state2_threshold20_path.py` — SHA-256 `ed68b02bb71564511894f0e9947e37da81791490f9cc13963e2c73565edbfd7f`
- Five prior verifiers under `tools/verify_environment_*path.py` or `tools/verify_environment_process_paths.py`
- `tools/build_original.py`, `tools/build_full_game_inventory.py`
- Six hash-bound reports under `build/research/environment-*-path-verification.json`
- `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.md`
- `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, this checkpoint

## Next

1. Trace threshold `0x46` special effects for arenas 0, 1, and 8, including subobject conditions and exact `CreateEffect` arguments.
2. Continue state-3 subtype 2 and remaining object-state branches in `func_80031FBC`.
3. Expand environment paths from real caller initialization and continue the broader collision/movement, player/combat, battle lifecycle, arena, frontend, audio/runtime and executable-layout backlog.

The whole-game decompilation remains active and incomplete.
