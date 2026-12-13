# Whole-game decompilation checkpoint — frontend mode-0 interpolation branches

## Recovery increment

Expanded `research/frontend_record_paths.cpp` with three readable path candidates in `func_800CECA8`:

- `FrontendWidgetMode0AdditionalSamplesPath`: computes cached samples at `record+0x4A`, `+0x4E`, and `+0x52` from `0x800CEED0` to `0x800CF068`, selecting formulas using flag bit 0. Pristine-DOL comparison: 45,568 cases.
- `FrontendWidgetMode0FlaggedSamplesPath`: handles the flag-bit-1 branch at `0x800CF068`. The set arm computes `record+0x56`, `+0x5A`, and `+0x5E`, then joins at `0x800CF9A4`; the clear arm branches to `0x800CF130` without changing the record. Comparison: 7,552 cases across both exits.
- `FrontendWidgetMode0UnflaggedSamplesPath`: computes the base-adjusted `+0x56`, `+0x5A`, and `+0x5E` samples from `0x800CF130` through join `0x800CF9A4`. Comparison: 14,464 cases.

All arithmetic models 32-bit PPC wraparound. The tests exercise lookup clamps, negative table indices, both flag branches, boundary values and deterministic random record fields, comparing the full 0x80-byte record at each exit. Following the shared source edits, the record-update path (1,348 cases) and initial sample path (3,224 cases) were also rerun and pass. Together, the five path reports total 72,156 passing comparisons. `func_800CECA8` remains assembly-backed; these path results do not count as full-function or byte recovery.

## Current inventory and build

Whole-function inventory remains 2,381 routines, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines. The 119-module original-source relocatable build succeeds; inventory refresh and 13-input reconciliation pass. The output does not match the DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest remains unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment updated `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`; added `tools/verify_frontend_widget_mode0_additional_samples.py`, `tools/verify_frontend_widget_mode0_flagged_samples.py`, and `tools/verify_frontend_widget_mode0_unflagged_samples.py`; generated the three corresponding reports and refreshed the two existing frontend reports and shared ELF. It also refreshed `build/original-build/original_recovered_all.o`, `build/original-build/original_build_manifest.json`, `research/FULL_GAME_PROGRESS.json`, `research/FULL_GAME_PROGRESS.md`, `research/MERGED_DECOMP_PROGRESS.json`, and `research/MERGED_DECOMP_PROGRESS.md`, and updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

Continue at `0x800CF204` into the next mode-dispatch arm and recover its sample writes through a coherent join. Then proceed through the remaining mode cases and loop back edge for the 64-record update. Continue broad engine, arena, audio/runtime and executable data/build recovery.
