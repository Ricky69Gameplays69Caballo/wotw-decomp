# Whole-game decompilation checkpoint — one active mode-3 callback

## Recovery increment

Added `FrontendWidgetMode3SamplesPath` and composed it into `FrontendWidgetOneMode3ActiveRecordPath`. The sample path computes the mode-3 base triplet from record origins at `+0x20/+0x24` and stepped values at `+0x30/+0x34`, then applies the bit-0-selected direct-axis or base-adjusted triplet. The mode-3 path also carries event bit `0x4000` through the shared conversion. `tools/verify_frontend_one_mode3_active_record.py` passes 1,152 whole-routine pristine-DOL comparisons with one active mode-3 record at each of the 64 positions and representative flags/volume pairs. It checks the entire callback table, consumer buffer, final selector, ordered stereo AI arguments, stack and saved r31.

One-active whole-routine scenarios now pass for modes 0, 1, 2 and 3, plus the all-inactive case. Multiple simultaneously active records remain outside the composed candidate; `func_800CECA8` stays assembly-backed, with all results recorded path-only and zero function/byte credit. All 22 frontend path verifiers pass against the current shared source hash, totaling 362,515 comparisons. All 21 previous checks were rerun after the source change.

## Current inventory and build

The original-source relocatable build succeeds. Inventory generation and 13-input reconciliation succeed. Whole-function coverage remains 2,381 total functions, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines (172,972 bytes). The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest is unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment changed `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`, added `tools/verify_frontend_one_mode3_active_record.py`, generated its report, reran all 21 prior frontend verifiers, rebuilt the original-source bundle/manifest, refreshed the full and reconciled inventories, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

1. Compose multiple active records, including mixed modes 0-3, across the 64 slots. Verify per-record state, independent output destinations and aliases, event-mask accumulation, stereo call order, and global selector updates.
2. Differentially compare all affected records and output buffers over varied positions/flags/modes. Promote the parent routine only after general full-function equivalence is established.
3. Continue broad whole-game work outside this routine across frontend progression, arena events, collision/movement, main loop/bootstrap, audio/runtime, and executable data/layout.
