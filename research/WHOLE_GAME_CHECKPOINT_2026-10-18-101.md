# Whole-game decompilation checkpoint — player combat target-distance refresh

## Recovery increment

Added `Func8004AFACTargetDistanceRefreshPath` to `research/player_combat_paths.cpp` for the displacement and refresh timer path beginning at `0x8004B94C`. It stages `target.x - owner.x`, zero vertical displacement, and `target.z - owner.z`. If `instance+0x44` is positive, the original subtracts `1/FPS`; when the result is less than or equal to zero, it sets flag bit 1 and continues at `0x8004BACC`. A nonpositive starting timer reaches `0x8004B9E8`. The 352 finite-input pristine-DOL comparisons pass across multiple frame rates, exact-expiry thresholds, adjacent float values, and randomized vectors/flags. NaN timer behavior is outside the evidence.

`func_8004AFAC` remains assembly-backed and this is path-only; it adds no routine or byte coverage. All 22 affected player/combat reports pass with current source hashes. The original-source bundle builds with 116 modules. Inventory remains 2,381 functions; 1,364 verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); and 355 SDK/runtime functions. Reconciliation checks 13 inputs. The relocatable build is not a matching DOL and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue from `0x8004B9E8` through random target rotation and the subsequent status-specific position/range updates, then recover stored-index and alternate branches. Continue broad coverage across attack, movement, battle lifecycle, frontend, arena, audio/runtime, and executable layout.
