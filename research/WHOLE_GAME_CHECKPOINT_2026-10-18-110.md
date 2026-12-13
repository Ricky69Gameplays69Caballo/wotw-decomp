# Whole-game decompilation checkpoint — frontend argument capture routine

## Recovery increment

Recovered `func_800BBEE4` as a complete readable C routine in `research/frontend_register_helpers.cpp`. The routine stores five incoming argument words into frontend state at `0x801F932C`, `0x801F9330`, `0x801F9334`, `0x801F933C`, and `0x801F9338`. `tools/verify_frontend_register_helpers.py` passes 1,026 complete DOL calls, comparing those globals, the surrounding 0x20-byte global window, preserved `r14-r31`, and the restored stack. The function is integrated into the original-source relocatable build and is credited as one verified 60-byte routine.

Kitchen event work remains as path-level evidence: `ProcessKitchenWaterAnimationPath` passes 13,312 cases and `ProcessKitchenPeriodicEffectGatePath` passes 6,912. The player-combat path suite remains separate from whole-routine counts.

The original-source relocatable build succeeds with 118 source modules. Inventory: 2,381 functions; 1,365 reconstructed and verified; 270,452/771,668 game-specific bytes (32.4020%); 661 assembly fallbacks (489,668 bytes); 355 SDK/runtime functions. Reconciliation checks 13 inputs. The object is not a matching DOL and has not been boot/play validated. Original DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`.

## Next

Continue frontend recovery from its callback state and inspect the larger `func_800CECA8` candidate. Broaden into engine `APP_Process__Fv` and additional arena-event processes while continuing the Kitchen and audio/runtime paths.
