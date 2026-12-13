# Whole-game decompilation checkpoint — player combat selected-target setup

## Recovery increment

Added `Func8004AFACSelectedTargetSetupPath` to `research/player_combat_paths.cpp` for the valid-index setup in `func_8004AFAC`, from `0x8004B73C` to the dependency boundary at `0x8004B7A0`. It stores the chosen index, reads the selected actor's position from the global actor table, copies the three position words to the caller frame, clears `instance+0x2D0`, and prepares arguments for `func_8004A1B4`. All 256 pristine-DOL comparisons pass across all 50 actor slots, comparing instance writes, copied vector, and helper arguments. The candidate records those arguments rather than calling the external helper; its internals are excluded. `func_8004AB18` selection itself is already separately reconstructed and verified.

The enclosing `func_8004AFAC` remains assembly-backed, and this path evidence earns no routine or byte credit. All 19 affected player/combat path reports pass with current source hashes. The original-source build succeeds with 116 modules. Inventory remains 2,381 functions; 1,364 verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); and 355 SDK/runtime functions. Reconciliation checks 13 inputs. The relocatable build is not a matching DOL and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue after the `func_8004A1B4` call and join handling, then trace the fallback path beginning at `0x8004B7A8` and the alternate routes through `0x8004B860` / `0x8004B8FC`. Continue broad recovery across attack, movement, battle lifecycle, frontend, arena, audio/runtime, and executable layout.
