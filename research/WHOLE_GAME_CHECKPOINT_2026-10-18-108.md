# Whole-game decompilation checkpoint — Kitchen water animation state

## Recovery increment

Added `ProcessKitchenWaterAnimationPath` in `research/kitchen_event_paths.cpp` for the Kitchen special-event process at `0x8006EDB4-0x8006EE38`. It increments the phase byte at `event+0xD1`, loads frame 8 on byte wrap and frame 7 at phase `0xF0`, then advances or reverses the frame counter at `event+0xC8` according to the direction flag at `event+0xCC`. Reaching the counter endpoints toggles that flag. The path has no calls or global dependencies.

`tools/verify_kitchen_water_animation_path.py` passes 13,312 pristine-DOL cases: every phase byte crossed with boundary/wraparound frame values and multiple direction-flag values, plus randomized cases. It compares all 0x200 event bytes at the path boundary. The path is integrated into the original-source bundle and recorded as path-level only; `Process__10CKitchenSE` remains incomplete.

The player-combat work this turn also corrected the description of the `0x8004BDAC` path: it arrives at an internal continuation block at `0x8004C2CC`, which calls the already reconstructed `func_8004D7F4`. Its renamed candidate is verified by 1,025 DOL cases, and all 28 player/combat path reports pass.

The original-source relocatable build succeeds with 117 source modules. Inventory: 2,381 functions; 1,364 reconstructed and verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); 355 SDK/runtime functions. Reconciliation checks 13 inputs. This is not a matching DOL and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue the Kitchen process beyond `0x8006EE38` and broaden into the largest uncovered frontend, arena-event, and engine-loop routines identified in the inventory. Keep routine-level coverage distinct from path evidence.
