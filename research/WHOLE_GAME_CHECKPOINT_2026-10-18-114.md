# Whole-game decompilation checkpoint — frontend next-mode base samples

## Recovery increment

Added readable C++ candidate `FrontendWidgetMode1BaseSamplesPath` in `research/frontend_record_paths.cpp` for the first three cached samples in the next frontend mode, from `0x800CF204` through `0x800CF2CC`. It computes the first two mapped values from the common record base at `+0x1C`, separate X/Y inputs at `+0x20` and `+0x24`, and offset `+0x28`; the third uses the base plus `+0x2C - 30`. It writes halfwords at `+0x3E`, `+0x42`, and `+0x46`.

`tools/verify_frontend_widget_mode1_base_samples.py` passes 40,464 pristine-DOL comparisons, checking the complete record over threshold combinations and deterministic randomized fields. All six frontend path verifiers were rerun against the final shared source and pass: 1,348 record-update cases; 3,224 initial mode-0 cases; 45,568 additional mode-0 cases; 7,552 bit-1 branch cases; 14,464 base-adjusted mode-0 cases; and 40,464 next-mode cases (112,620 total). Their reports all bind the same current C++ source SHA-256. These are path-only checks; `func_800CECA8` remains assembly-backed and earns no full-function or byte credit.

## Current inventory and build

Whole-function inventory remains 2,381 routines, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines. The 119-module original-source relocatable build succeeds; inventory refresh and 13-input reconciliation pass. The output does not match the DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest remains unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment updated `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`, added `tools/verify_frontend_widget_mode1_base_samples.py`, generated its hash-bound report, and refreshed all five existing frontend path reports and the shared ELF. It also refreshed the original-source bundle and manifest, full/reconciled inventory reports, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

Continue mode 1 at `0x800CF2CC`: recover the flag-selected additional triplet and the other branch through their join, then proceed through the remaining mode cases and the 64-record loop. Continue engine, arena-event, audio/runtime and executable data/build recovery across the whole title.
