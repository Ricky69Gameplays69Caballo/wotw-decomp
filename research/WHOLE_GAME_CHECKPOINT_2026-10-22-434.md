# Whole-game checkpoint 434 — func_800823FC scale by 2^n

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added `func_800823FC(int32_t count, float value)` (284 bytes original) to `research/whole_routine_candidates.cpp`. It scales the single-precision value by 2^count by rewriting the exponent field. Subnormals are scaled up by 2^25 first. Results that leave the normal range are clamped with ±1e30f or ±1e-30f, and results just below it are scaled by 2^-25. The constants are read from the DOL at 0x80259498 to 0x802594A4. The sign transfer at 0x80082518 is ported inline as `CopySignSingle`.

## Verification

`tools/verify_whole_routine_func_800823fc.py` passes **96 pristine-DOL comparisons**. The routine's two bl sites to 0x80082518 are decoded and asserted. The raw f1 result is compared bit for bit. The cases include zero, infinities, NaNs, subnormals, the clamp boundaries at ±50000 and the exponent limits, and random patterns.

## Build and inventory

- Sweep: 127 whole-routine verifiers run, 0 failures.
- Build: `tools/build_original.py` succeeded.
- Kitchen render: 1,536 pristine-DOL cases pass.
- Inventory: **1,626 / 2,387 functions verified**, 317,808 verified bytes (**38.54% of game code**), 406 assembly fallbacks (442,312 bytes).
- Reconcile: 38.54% verified, 61.46% remaining.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_80082518` is executed natively in the original and ported inline in the candidate, not separately verified as its own routine.
