# Whole-game decompilation checkpoint — one active mode-2 callback

## Recovery increment

Verified that mode 2 follows the same `0x800CF204` sample-processing branch as mode 1 in `func_800CECA8` by adding `tools/verify_frontend_one_mode2_active_record.py`. It runs the composed one-active-record candidate with the global mode set to 2 and compares the complete pristine-DOL routine from `0x800CECA8` through `0x800CFD24`. All 1,152 cases pass with the active record at every slot position and representative record flags/volume selectors, checking the callback table, destination buffer, selector, ordered stereo calls, stack, and saved r31.

One-active mode 0, mode 1, and mode 2 scenarios now pass, as does the all-inactive scenario. Multiple active records and mode 3 are still incomplete; `func_800CECA8` remains assembly-backed and all these results remain path-only with zero function/byte credit. All 21 frontend path reports pass, totaling 361,363 comparisons. The original-source build remains current because the C++ source did not change this increment; inventory generation and 13-input reconciliation pass.

## Current inventory and build

The original-source relocatable build succeeds. Inventory generation and 13-input reconciliation succeed. Whole-function coverage remains 2,381 total functions, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines (172,972 bytes). The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest is unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment added `tools/verify_frontend_one_mode2_active_record.py`, generated its report, updated `tools/build_full_game_inventory.py`, regenerated the full inventory and reconciled progress from 13 inputs, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. The candidate C++ source and original-source bundle are unchanged from checkpoint 125.

## Next

1. Compose multiple simultaneously active records for modes 0-2, including distinct and aliased output destinations, per-record state/snapshot updates, and call ordering.
2. Recover and compose mode 3 at `0x800CF640-0x800CF9A4` and determine the behavior of other signed modes across active records.
3. Compare mixed active/null records and mode combinations over all 64 slots before claiming general `func_800CECA8` equivalence.
4. Continue broad whole-game recovery across other frontend systems, arena events, collision/movement, engine main loop/bootstrap, audio/runtime, and executable data/layout.
