# Whole-game decompilation checkpoint — frontend mode-0 samples

## Recovery increment

Added readable C++ candidate `FrontendWidgetMode0BaseSamplesPath` in `research/frontend_record_paths.cpp` for the first three cached mode-0 samples in `func_800CECA8`, from `0x800CEE18` through `0x800CEED0`. It maps `record+0x1C + record+0x28` into two halfwords (`+0x3E`, `+0x42`) and `record+0x1C + record+0x2C - 30` into a third (`+0x46`), applying the same signed clamp, lookup table and sentinel behavior as the DOL.

`tools/verify_frontend_widget_mode0_samples.py` passes 3,224 pristine-DOL cases. Fixtures cross the clamp thresholds and signed-overflow edges, then add 2,048 deterministic randomized 32-bit field sets. It compares the complete 0x80-byte record at the boundary. The earlier callback record update verifier was rerun after the shared source changed and still passes 1,348 cases. Both are path-only evidence; `func_800CECA8` remains assembly-backed and receives no function or byte credit.

## Current inventory and build

Whole-function inventory remains 2,381 routines, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines. The 119-module original-source relocatable build succeeds; inventory refresh and 13-input reconciliation pass. The output does not match the DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest remains unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment changed `research/frontend_record_paths.cpp`, added `tools/verify_frontend_widget_mode0_samples.py`, and updated `tools/build_full_game_inventory.py`. It generated `build/research/frontend-widget-mode0-samples-verification.json` and refreshed `build/research/frontend_record_paths.elf`, `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`, `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.json`, and `research/MERGED_DECOMP_PROGRESS.md`; it also updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

Continue the mode-0 path at `0x800CEED0`, covering the dependent sample branches and remaining writes through its join at `0x800CF204`. Then recover mode dispatch cases and the 64-record loop in larger cohesive pieces. Broaden again into `APP_Process`, arena events, runtime and original executable data/build layout.
