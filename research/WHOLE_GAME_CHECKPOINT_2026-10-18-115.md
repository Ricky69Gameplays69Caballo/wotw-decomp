# Whole-game decompilation checkpoint — frontend mode-1 sample branches

## Recovery increment

Expanded `research/frontend_record_paths.cpp` with two readable C++ paths in `func_800CECA8` mode 1:

- `FrontendWidgetMode1FlaggedSamplesPath` starts at `0x800CF2CC`. When flag bit 0 is set, it computes samples at `record+0x4A`, `+0x4E`, and `+0x52`, then exits at `0x800CF484`; when clear, it leaves the record untouched and follows the alternate entry at `0x800CF3A4`. Its verifier passes 87,040 pristine-DOL cases across both exits.
- `FrontendWidgetMode1UnflaggedSamplesPath` covers the alternate formulas from `0x800CF3A4` through the same `0x800CF484` join. Its verifier passes 24,832 pristine-DOL cases.

Both compare the full 0x80-byte record and exercise signed lookup boundaries, 32-bit wrapped sums, flags and deterministic random inputs. All eight frontend verifiers were rerun against the final source and pass: 224,492 total comparisons. Their reports bind the same current `research/frontend_record_paths.cpp` SHA-256. `func_800CECA8` remains assembly-backed; path evidence does not give full-function or byte credit.

## Current inventory and build

Whole-function inventory remains 2,381 routines, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines. The 119-module original-source relocatable build succeeds; inventory refresh and 13-input reconciliation pass. The output does not match the DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest remains unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment updated `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`, added `tools/verify_frontend_widget_mode1_flagged_samples.py` and `tools/verify_frontend_widget_mode1_unflagged_samples.py`, created the two new reports, and refreshed the six earlier frontend reports and shared ELF. It also refreshed the original-source bundle/manifest, full and reconciled inventory reports, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

Continue at `0x800CF484` through the next mode-1 flag branch and its alternate sample triplet. Then map the remaining dispatch modes and the 64-record loop/back edge. Keep broad engine, arena-event, audio/runtime, and original executable data/build recovery moving alongside frontend recovery.
