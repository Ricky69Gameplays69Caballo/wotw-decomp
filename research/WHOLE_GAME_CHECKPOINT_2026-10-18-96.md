# Whole-game decompilation checkpoint — player combat post-query range path

## Recovery increment

Added `Func8004AFACPostQueryRangePath` to `research/player_combat_paths.cpp` for the threshold and range logic after the `func_8004AE64` target query, at `0x8004B5A0-0x8004B6CC`. Its 496 finite-input DOL comparisons exercise systematic branch gates, threshold boundary neighbors, and randomized values. The downstream optional helper at `0x800457A4` is intercepted at its entry. This evidence verifies only the bounded path and its outputs; it does not reconstruct the full `func_8004AFAC` function or the helper body. NaN cases were excluded after a Unicorn trace discrepancy, so unordered floating-point behavior remains open.

The source candidate is included in the original-source build. Build succeeded with 116 modules. Inventory remains 2,381 functions; 1,364 verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); and 355 SDK/runtime functions. Reconciliation checks 13 inputs. The relocatable object is not a matching DOL, and no whole-game boot/play validation has been performed. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue `func_8004AFAC` from `0x8004B6CC` through the remaining target selection and output logic, then expand into attack, movement, and battle lifecycle. Keep whole-game breadth moving across frontend, arena, audio/runtime, bootstrap, data layout, and matching work.
