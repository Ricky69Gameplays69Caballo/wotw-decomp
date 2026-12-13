# Whole-game decompilation checkpoint — simultaneous mode-0 callback records

## Recovery increment

Added `tools/verify_frontend_multiple_mode0_active_records.py` to extend the tested `func_800CECA8` scenario to simultaneous active mode-0 records. All 140 pristine-DOL comparisons pass for 2, 4, 8, or 64 active records at varied slots, with distinct per-record consumer buffers and aliased buffers. Checks include the full callback table, every destination buffer, global volume selector, ordered stereo calls, restored stack, and saved r31. One test attempt with the old 16,000-instruction ceiling stopped in the 64-active fixture; the corrected 200,000-instruction budget completed successfully. The result is scenario-specific path evidence only.

The 23 frontend path reports now total 362,655 comparisons. The candidate wrapper already iterates all 64 records, but simultaneous mode-0 evidence does not establish arbitrary mixtures of modes, flags, and alias patterns; `func_800CECA8` remains assembly-backed and receives no full-function/byte credit.

## Current inventory and build

Inventory generation and 13-input reconciliation succeed. The original-source relocatable build manifest remains successful and current because no candidate source changed. Whole-function coverage remains 2,381 total functions, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines (172,972 bytes). This is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest is unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment added the multiple-active verifier/report, added its path-only entry to `tools/build_full_game_inventory.py`, refreshed the full and reconciled inventories, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. No candidate C++ source changed.

## Next

1. Verify simultaneous mixed-mode 0-3 records across 64 slots, including independent/aliased destinations, event-mask accumulation, stereo-call order, and global selector updates.
2. Expand flags and cross-record aliasing interactions for mode mixtures; retain the parent routine as assembly-backed until arbitrary full-function equivalence is demonstrated.
3. Continue broad whole-game recovery across frontend progression, arena events, collision/movement, main loop/bootstrap, audio/runtime, and executable data/layout.
