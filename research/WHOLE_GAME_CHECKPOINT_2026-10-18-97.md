# Whole-game decompilation checkpoint — player combat post-query route gate

## Recovery increment

Added `Func8004AFACPostQuerySelectRoute` to `research/player_combat_paths.cpp` for the owner-state gate beginning at `0x8004B6CC`. It reads the actor state/mode bytes through the owner pointer and uses the enclosing function's `r24`, `r18`, `r15`, and CR4 values to classify control flow. 1,024 exhaustive and randomized comparisons against the pristine DOL match the final destinations `0x8004B734`, `0x8004B860`, and `0x8004B8FC`, including execution through the internal continuation at `0x8004B714`.

This verifies only the gate and route selection; the target-selection helper beginning at `0x8004B734` and the code after the alternate route labels remain unrecovered. `func_8004AFAC` remains assembly-backed. All 18 affected player/combat path reports pass after refreshing source-bound evidence. The original-source build succeeds with 116 modules. Inventory remains 2,381 functions; 1,364 verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); and 355 SDK/runtime functions. Reconciliation checks 13 inputs. The relocatable object is not a matching DOL and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Recover the target-selection routine reached at `0x8004B734` and the related alternate handling at `0x8004B860` and `0x8004B8FC`; then broaden player/combat into attack, movement, and battle lifecycle while continuing across the full executable.
