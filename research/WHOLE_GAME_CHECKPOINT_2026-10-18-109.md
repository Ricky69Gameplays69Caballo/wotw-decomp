# Whole-game decompilation checkpoint — Kitchen periodic effect gate

## Recovery increment

Added `ProcessKitchenPeriodicEffectGatePath` in `research/kitchen_event_paths.cpp` for `Process__10CKitchenSE` beginning at `0x8006EFBC`. It increments the phase byte at `event+0xD0` and the 16-bit timer at `event+0xD8` by `0x30`. When the incremented phase reaches 60, it replaces that phase with the low byte of the prior mesh-loop result. It routes to the periodic effect block at `0x8006F00C` when the phase is divisible by 30; otherwise it continues at `0x8006F040`. The call that creates the effect is not included.

`tools/verify_kitchen_periodic_effect_gate.py` passes 6,912 pristine-DOL comparisons. Fixtures cover all 256 starting phase bytes, timer boundary/wrap values, multiple prior loop results, and randomized cases. The earlier `ProcessKitchenWaterAnimationPath` remains passing for 13,312 cases against the same source revision. Both are integrated as path-level recovery; `Process__10CKitchenSE` remains an assembly fallback at whole-function level.

The original-source relocatable build succeeds with 117 source modules. Inventory: 2,381 functions; 1,364 reconstructed and verified; 270,392/771,668 game-specific bytes (32.3942%); 662 assembly fallbacks (489,728 bytes); 355 SDK/runtime functions. Reconciliation checks 13 inputs. The output is not a matching DOL and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Broaden into the large frontend and engine byte gaps, beginning with `func_800CECA8` and `APP_Process__Fv`, while continuing the remaining Kitchen process and audio/runtime recovery.
