# Whole-game decompilation checkpoint — frontend pending sample commit

## Recovery increment

Added `FrontendWidgetCommitPendingSamplePath` in `research/frontend_record_paths.cpp` for the common block `0x800CF9A4-0x800CFA00` in `func_800CECA8`. It clears the callback state bit at `record+4` and sets its snapshot bit. When a sample change is pending, it copies the previous cached halfword to `destination+0x19C`, computes the signed truncating per-frame delta (`(current - previous) / 160`) into `destination+0x19E`, and sets bit `0x200` in the destination flags. The verifier also compares the final local `r6`/`r7` values at the join.

`tools/verify_frontend_widget_pending_sample_commit.py` passes 2,336 pristine-DOL cases, covering pending/no-pending paths, signed division thresholds, halfword extremes, randomized records and destination state. All eleven frontend reports were rerun against the final candidate source and pass: 338,700 DOL comparisons total, with matching source hashes. `func_800CECA8` remains assembly-backed; these are path-only records and do not grant full-function or byte coverage credit.

## Current inventory and build

Whole-function inventory remains 2,381 routines, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). There are 661 assembly fallbacks (489,668 bytes) and 355 SDK/runtime routines. The 119-module original-source relocatable build succeeds; inventory refresh and 13-input reconciliation pass. The output does not match the DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

The baseline manifest remains unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). This increment updated `research/frontend_record_paths.cpp` and `tools/build_full_game_inventory.py`, added `tools/verify_frontend_widget_pending_sample_commit.py`, generated its report, and refreshed the ten earlier frontend reports plus the shared ELF. It also refreshed the original-source bundle/manifest, full and reconciled inventory reports, `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint.

## Next

Continue at `0x800CFA00` through the sample-to-consumer conversion and event-bit accumulation to its join at `0x800CFCA0`. Then connect those verified slices to the 64-record loop, remaining mode 3 path, and caller behavior. Continue whole-game engine, arena, audio/runtime and original data/build recovery.
