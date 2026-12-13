# Whole-game decompilation checkpoint — player combat stored-index route

## Recovery increment

Added `Func8004AFACStoredIndexBranchPath` to `research/player_combat_paths.cpp` for the stored-index branch beginning at `0x8004BD20`. For a signed stored index of `-1`, the original DOL routes to `0x8004C418`; other tested indices route to `0x8004BD2C`. The candidate models only this branch and does not modify instance memory. `tools/verify_player_combat_stored_index_branch.py` passes 256 pristine-DOL cases, including boundary values and randomized signed 32-bit indices.

The previous cooldown-reset/threshold-roll path remains verified for 4,608 cases. All 25 player/combat path verifiers pass with the current source hash. Both additions are path-level only and add no whole-function or byte credit.

The original-source relocatable build succeeds with 116 modules. Inventory: 2,381 functions; 1,364 reconstructed and verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); 355 SDK/runtime functions. Reconciliation checks 13 inputs. The output is not a matching DOL and has not been boot/play validated. DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue from `0x8004BD2C` through the indexed-target helper and status-specific updates, then broaden further through combat, movement, battle lifecycle, frontend, arena, audio/runtime, bootstrap, and executable layout.
