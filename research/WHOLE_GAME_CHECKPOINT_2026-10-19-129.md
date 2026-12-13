# Whole-game decompilation checkpoint — simultaneous records in global modes 1–3

## Recovery increment

Added `tools/verify_frontend_multiple_mode123_active_records.py`. It runs the full `func_800CECA8` DOL routine against the existing mode-specific candidates for global modes 1, 2, and 3. All 420 cases pass, covering 2, 4, 8, or 64 active records; varied slots and flags; distinct and aliased consumer buffers; complete callback table and destination checks; final volume selector; ordered stereo calls; restored stack; and saved r31. Mode 2 correctly routes through the shared mode-1 branch. Each invocation has one global mode: modes cannot differ by record because dispatch reads a shared global once per record. These are verified scenarios, not complete arbitrary-input function equivalence.

Together with the prior 140 mode-0 multi-record cases, simultaneous records now pass in every supported global mode 0–3. The 24 frontend path reports total 363,075 differential comparisons. No candidate C++ code changed and `func_800CECA8` remains assembly-backed; path results receive no function or byte credit.

## Current inventory and build

Inventory generation and 13-input reconciliation succeed. Original-source relocatable build manifest remains successful and current. Whole-function coverage remains 2,381 total routines, 1,365 verified, and 270,452 / 771,668 game-specific bytes (32.4020%). Assembly fallbacks: 661 routines / 489,668 bytes; SDK/runtime: 355 / 172,972 bytes. The output is not a matching DOL and has not been boot/play validated. Target DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Changed paths relative to `BASELINE_MANIFEST.json`

Baseline manifest unchanged (SHA-256 `5764fb0d3b8000cf5251544e54f5d04baf8dfd6786e89711d2a58dbf2e9ed154`). Added the multiple-mode verifier and its bound report; added its scenario entry to `tools/build_full_game_inventory.py`; refreshed full/reconciled inventory; updated `WORKSPACE_STATUS.txt`, `NEXT_STEPS.txt`, and this checkpoint. No game candidate source changed.

## Next

1. Audit the remaining mode-dispatch cases (negative and >=4 global modes) and full argument/state interactions; do not promote `func_800CECA8` absent general full-function proof.
2. Resume broad decompilation outside this frontend loop. Prioritize the original main/bootstrap and gameplay execution path or remaining collision/movement callers based on current inventory and dependency evidence.
3. Keep the two completion axes distinct: readable, behaviorally verified C/C++ recovery and exact original binary/layout matching. Neither is complete.
