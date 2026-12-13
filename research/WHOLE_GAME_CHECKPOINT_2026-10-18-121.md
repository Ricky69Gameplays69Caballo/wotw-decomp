# Whole-game decompilation checkpoint — frontend active-record gate

## Recovery increment

Added `FrontendWidgetRecordActiveGatePath` in `research/frontend_record_paths.cpp` for `func_800CECA8` from loop header `0x800CECDC` through the active/inactive decision at `0x800CECF0` or `0x800CFCA0`. It reads the slot's first word, initializes `r6` and `r7` to zero, preserves the callback record cursor and CTR, and skips a null slot to the loop tail. `tools/verify_frontend_record_active_gate.py` passes 2,053 pristine-DOL cases with null, boundary, and randomized pointer values, comparing the target and all relevant preserved/initialized registers.

All 16 frontend callback path reports pass against the current shared source hash, totaling 353,299 comparisons. All 15 preceding segments were rerun after the source change. The loop entry setup and full 64-iteration composition remain incomplete; this gate is path-only and receives no parent function/byte credit.

## Current inventory and build

The original-source relocatable build succeeds. Inventory generation and 13-input reconciliation succeed. Whole-function coverage remains 2,381 total functions, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines (172,972 bytes). Path-only evidence yields no function or byte credit. The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest is unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment changed `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`, added `tools/verify_frontend_record_active_gate.py`, generated its report, reran all 15 prior frontend path verifiers, rebuilt the original-source bundle/manifest, refreshed the full and reconciled inventories, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

1. Recover the entry preamble `0x800CECA8-0x800CECDC`, including the 64-count CTR initialization, record cursor, lookup table base, stack save/restore contract, and magic division constant.
2. Compose and verify complete loop behavior across active and inactive slots, connecting active-gate, per-record state, mode dispatch, all sample paths, conversion, and back edge over all 64 records. Compare memory and live register state against the pristine DOL.
3. Integrate the verified post-loop volume ramp, including global selector changes and ordered stereo call arguments.
4. Recover remaining mode-3/caller behavior and continue the broader game subsystems and executable data/layout work. Keep whole-function credit unchanged until full routine equivalence is proven.
