# Whole-game decompilation checkpoint — player combat cooldown reset roll

## Recovery increment

Added `Func8004AFACCooldownResetRollPath` to `research/player_combat_paths.cpp` for `func_8004AFAC` from `0x8004BCBC` to the boundary at `0x8004BD20`. This slice resets the timer at `instance+0x44`, calls `rand()`, computes the random value modulo 100, compares against the signed threshold byte at `instance+0x2EF`, stores a 0/1 result at `instance+0x38`, and stores `-1.0f` at `instance+0x10` when the frame flag at `frame+0x74` is zero. The stored-index comparison beginning at `0x8004BD20` is not included. The `rand()` dependency is intercepted in the verifier.

`tools/verify_player_combat_cooldown_reset_roll.py` passes 4,608 pristine-DOL comparisons across all signed byte thresholds, threshold-adjacent residues, both frame-flag values, and target-index fixtures. All 24 `verify_player_combat_*.py` reports pass with the current source hash. The path is recorded in the full-game inventory as path-level recovery only and contributes no routine or byte credit.

The original-source relocatable build succeeds with 116 modules. Inventory: 2,381 functions; 1,364 reconstructed and verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); 355 SDK/runtime functions. Reconciliation checks 13 inputs. The build is not a matching DOL and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue at `0x8004BD20` through the stored-index test and status-specific range/timer/index updates. Continue whole-game recovery across movement/combat, battle lifecycle, frontend progression, arenas, audio/runtime, bootstrap, and executable layout. Keep readable C/C++ recovery, assembly-backed matching, and path-only evidence as separate measures.
