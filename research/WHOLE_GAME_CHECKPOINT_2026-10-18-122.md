# Whole-game decompilation checkpoint — frontend loop entry setup

## Recovery increment

Added `FrontendWidgetLoopEntryPath` in `research/frontend_record_paths.cpp` for the entry prologue of `func_800CECA8`, from `0x800CECA8` through loop header `0x800CECDC`. It allocates a 0xC0-byte frame, saves incoming LR and r31, initializes CTR to 64, loads the callback-record cursor `0x80243580`, lookup-table root `0x8018E3D0`, magic divider `0x66666667`, and working constant `0x00010000`. `tools/verify_frontend_loop_entry.py` passes 512 pristine-DOL cases comparing loop-header registers and the two saved stack words across randomized stack locations, LR, and r31 values.

All 17 frontend callback path reports pass against the current shared source hash, totaling 353,811 comparisons. All 16 preceding path verifiers were rerun after the source change. The loop entry, active gate, per-record update/dispatch/sample paths, conversion, back edge, and exit ramp now have individually checked segments, but their full 64-iteration composition has not yet been reconstructed or compared. All these additions remain path-only and earn no parent function/byte credit.

## Current inventory and build

The original-source relocatable build succeeds. Inventory generation and 13-input reconciliation succeed. Whole-function coverage remains 2,381 total functions, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines (172,972 bytes). Path-only evidence yields no function or byte credit. The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest is unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment changed `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`, added `tools/verify_frontend_loop_entry.py`, generated its report, reran all 16 prior frontend path verifiers, rebuilt the original-source bundle/manifest, refreshed the full and reconciled inventories, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

1. Compose the verified loop setup and 64 slot iterations into a whole-loop model. Preserve all updated callback-record bytes, cursor and CTR state, branch-specific r6/r7/r8/r9 values, and consumer output bytes at each iteration boundary.
2. Differentially compare the complete 64-slot loop with mixtures of null and active records, all modes, pending/snapshot flags, and sample boundaries. Only then integrate the already verified post-loop volume ramp.
3. Recover remaining mode-3/caller behavior and continue broad whole-game work across frontend progression, arena events, collision/movement, engine main loop/bootstrap, audio/runtime, and executable data/layout.
