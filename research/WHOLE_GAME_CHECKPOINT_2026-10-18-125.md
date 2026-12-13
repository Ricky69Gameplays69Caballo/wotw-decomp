# Whole-game decompilation checkpoint — one active mode-1 callback

## Recovery increment

Added `FrontendWidgetOneMode1ActiveRecordPath` as a composed whole-routine candidate for `func_800CECA8` with exactly one active mode-1 callback among 63 inactive slots. It routes the record through state/snapshot normalization, mode dispatch, mode-1 base samples, both independent bit-selected sample triplets (including their clear-bit alternate formulas), pending commit, consumer conversion, loop progression, and the post-loop volume ramp. `tools/verify_frontend_one_mode1_active_record.py` passes 1,152 pristine-DOL comparisons with the active slot at every index and representative flag/volume combinations. Comparisons cover the full callback table, complete consumer buffer, current selector, ordered stereo AI call arguments, stack, and saved r31.

Both one-active mode-0 and one-active mode-1 whole-routine scenarios pass. Multiple simultaneously active records and modes 2-3 are not yet composed, so `func_800CECA8` remains incomplete; inventory retains path-only status and zero function/byte credit. All 20 frontend reports pass against the current shared source hash, totaling 360,211 comparisons. All 19 preceding frontend verifiers were rerun after the source change.

## Current inventory and build

The original-source relocatable build succeeds. Inventory generation and 13-input reconciliation succeed. Whole-function coverage remains 2,381 total functions, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines (172,972 bytes). Path-only evidence yields no function or byte credit. The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest is unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment changed `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`, added `tools/verify_frontend_one_mode1_active_record.py`, generated its report, reran all 19 prior frontend path verifiers, rebuilt the original-source bundle/manifest, refreshed the full and reconciled inventories, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

1. Compose several active mode-0/mode-1 records in one loop and compare output-buffer aliasing, event bits, state updates, and call effects.
2. Compose mode-2 processing if it shares mode-1 formulas, then recover mode-3 branches at `0x800CF640-0x800CF9A4` and other signed modes.
3. Verify mixed active/null records and mode combinations across all 64 entries against the pristine DOL. Promote the function only after general whole-function equivalence.
4. Continue broad whole-game work outside this frontend routine across progression, arena events, collision/movement, main-loop/bootstrap, audio/runtime, and executable data/layout.
