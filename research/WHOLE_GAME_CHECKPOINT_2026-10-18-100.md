# Whole-game decompilation checkpoint — player combat target-update comparison

## Recovery increment

Added `Func8004AFACTargetUpdateComparePath` to `research/player_combat_paths.cpp` for the shared target-update path from `0x8004B8FC` through the equality check at `0x8004B94C`. It clears `instance+0x2D0`, prepares the call arguments for `func_8004A1B4`, then compares each coordinate in the staged vector at frame `+0x28` with the updated vector at `+0x38`; if all three match, it sets the enclosing routine's match flag. The helper is intercepted at entry and the verifier writes a controlled return-vector fixture. All 256 pristine-DOL comparisons pass, including exact matches, single-coordinate mismatches, signed-zero equality, argument capture, and the halfword clear. The helper implementation and following range/rotation logic remain unverified by this candidate.

`func_8004AFAC` remains assembly-backed; this path adds no function or byte credit. All 21 affected player/combat reports pass with current source hashes. The original-source bundle builds with 116 modules. Inventory remains 2,381 functions; 1,364 verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); and 355 SDK/runtime functions. Reconciliation checks 13 inputs. This is a relocatable object, not a matching DOL, and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue from `0x8004B94C` into the target range and rotation updates, then cover stored-index handling and the remaining alternate routes. Continue broad recovery across attack, movement, battle lifecycle, frontend, arena, audio/runtime, and executable layout.
