# Whole-game decompilation checkpoint — one active mode-0 callback

## Recovery increment

Added `FrontendWidgetOneMode0ActiveRecordPath` as a composed whole-routine candidate for `func_800CECA8` with exactly one active mode-0 callback record among 63 inactive slots. The candidate routes the active record through cached-value/pending/snapshot normalization, mode dispatch, all mode-0 sample branches, consumer pending commit and pair conversion, then iterates the remaining slots and applies the post-loop volume ramp. `tools/verify_frontend_one_mode0_active_record.py` passes 1,152 pristine-DOL whole-routine comparisons. Fixtures place the active record at every one of 64 positions and cover representative flag combinations and volume-selector pairs; comparisons check the full 64-record table, complete 0x200-byte consumer buffer, final selector, ordered stereo AI arguments, stack restoration, and saved r31.

This is one-active-mode-0 scenario evidence, not complete behavior for the function. Multi-active slots and modes 1-3 remain outside the composed candidate; the inventory records path-only evidence and gives no function/byte credit. All 19 frontend reports pass against the current shared source hash, totaling 359,059 comparisons. All 18 preceding frontend path verifiers were rerun after the source change.

## Current inventory and build

The original-source relocatable build succeeds. Inventory generation and 13-input reconciliation succeed. Whole-function coverage remains 2,381 total functions, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines (172,972 bytes). Path-only evidence yields no function or byte credit. The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest is unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment changed `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`, added `tools/verify_frontend_one_mode0_active_record.py`, generated its report, reran all 18 prior frontend path verifiers, rebuilt the original-source bundle/manifest, refreshed the full and reconciled inventories, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

1. Extend composed verification to multiple active records in the same 64-slot loop, preserving output-buffer aliasing, per-record flag state, event-bit accumulation, and selector side effects.
2. Compose and compare active mode-1 paths, including both independent sample flag branches.
3. Recover mode 3 and other signed modes, then test mixed active/null slots across the full 64 iterations against the pristine DOL.
4. Once every branch and observable state is composed and differentially checked, promote `func_800CECA8` from assembly-backed to readable source with whole-function credit. Continue broad whole-game recovery across other subsystems.
