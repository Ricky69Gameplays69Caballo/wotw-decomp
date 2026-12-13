# Whole-game decompilation checkpoint — complete all-inactive callback-loop path

## Recovery increment

Added `FrontendWidgetAllInactive64SlotPath` to `research/frontend_record_paths.cpp` as a composed whole-routine candidate for the all-inactive scenario in `func_800CECA8`. It scans all 64 callback slots, each with a null first-word pointer, takes the inactive skip edge for every slot, runs the post-loop volume-selector adjustment, records the ordered stereo call arguments, and returns. `tools/verify_frontend_all_inactive_loop.py` executes the pristine DOL routine from `0x800CECA8` through `0x800CFD24` for all 4,096 target/current selector pairs from 0-63. Each comparison checks all 64 record bytes remain unchanged, final global current selector, ordered left/right AI volume arguments, restored stack, and restored r31.

This verifies one complete routine scenario, not the general routine: active-record behavior is explicitly outside the candidate. Inventory keeps this at path-only status with no whole-function or byte credit. All 18 frontend path reports pass against the current shared source hash, totaling 357,907 comparisons. All 17 preceding path verifiers were rerun after the source change.

## Current inventory and build

The original-source relocatable build succeeds. Inventory generation and 13-input reconciliation succeed. Whole-function coverage remains 2,381 total functions, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines (172,972 bytes). Path-only evidence yields no function or byte credit. The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest is unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment changed `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`, added `tools/verify_frontend_all_inactive_loop.py`, generated its report, reran all 17 preceding frontend path verifiers, rebuilt the original-source bundle/manifest, refreshed the full and reconciled inventories, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

1. Compose the active-record path across all 64 slots: integrate per-record flag normalization/snapshot copy, mode selection, mode-specific sample updates, pending-sample commit, output conversion, and cursor/CTR progression.
2. Differentially test mixed null/active callback records across all 64 iterations, comparing full callback table and consumer-output memory, selector globals, external AI-call arguments, and caller register/stack restoration.
3. Integrate the full active and inactive paths with the post-loop ramp, recover remaining mode-3/caller behavior, and claim `func_800CECA8` only after general whole-function equivalence.
4. Continue broad whole-game recovery across frontend progression, arena events, collision/movement, engine main loop/bootstrap, audio/runtime, and executable data/layout.
