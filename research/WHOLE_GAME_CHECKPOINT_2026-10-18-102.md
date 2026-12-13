# Whole-game decompilation checkpoint — player combat category-gated refresh roll

## Recovery increment

Added `Func8004AFACRefreshTimerRollPath` to `research/player_combat_paths.cpp` for the roll from `0x8004B9E8` through the timer store at `0x8004BACC`. The path skips random selection when the live timer is the `-1.0` sentinel or the category is unsupported. Otherwise it calls `rand()`, compares its value modulo 100 with the signed byte at `instance+0x2E4` plus 25, and conditionally writes a timer value. Category `0x16` uses the computed timer even when the roll does not fall below the threshold; the other five accepted categories write the sentinel on that outcome. The computed timer is `(100 - trunc(4 * threshold / 5)) / 100.0f`.

The verifier intercepts `rand()` and supplies controlled return values. It tests every signed selector-byte value, all six supported categories, unsupported categories, the `-1.0` timer sentinel, and roll values on/around threshold edges. All 6,168 pristine-DOL comparisons pass. The random-number implementation and subsequent status-specific processing are outside this path. `func_8004AFAC` remains assembly-backed; this path adds no routine or byte coverage.

All 23 affected player/combat reports pass with current source hashes. The original-source build succeeds with 116 modules. Inventory remains 2,381 functions; 1,364 verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); and 355 SDK/runtime functions. Reconciliation checks 13 inputs. The relocatable build is not a matching DOL and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue from `0x8004BAD0` through status-specific range, timer, and stored-target updates. Broaden into attack, movement, battle lifecycle, frontend, arena, audio/runtime, and executable-layout recovery.
