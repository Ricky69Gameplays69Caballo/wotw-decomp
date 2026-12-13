# Whole-game checkpoint 436 — func_800AE944, func_800BC040, func_800BFB0C, func_800A1018

Date: 2026-10-22  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Changes

- `func_800AE944`: slot reset walker. It finds the first slot at or after 2 whose word is 0xFF, resets matching rows, and clears two halfword arrays through the cache helper 0x80089D50.
- `func_800BC040`: float table rebuild at 0x801F9340 to 0x801F937C, scaled by 0x800F8690 or 0x800F8694 according to func_800B6E08.
- `func_800BFB0C`: compacts the word array at 0x802583F8 + 0x32C after the first match, decrementing the count at +0x1C. Calls func_800BFACC and func_800C16A0.
- `func_800A1018`: classifies a buffer against the record at argument1+0x10C and the built-in key at 0x801EFB70. Returns -4, 0 or -10. Calls func_800C91D4 at six sites.

## Verification

Each has a verifier with 96 pristine-DOL comparisons, all passing:
- `tools/verify_whole_routine_func_800ae944.py`
- `tools/verify_whole_routine_func_800bc040.py`
- `tools/verify_whole_routine_func_800bfb0c.py`
- `tools/verify_whole_routine_func_800a1018.py` (return values -10: 43, 0: 41, -4: 12)

Callees are decoded from the DOL, intercepted in both machines, and not re-executed. Their side effects are not modelled.

## Build and inventory

- Sweep: 131 whole-routine verifiers run, 0 failures.
- Build: `tools/build_original.py` succeeded.
- Kitchen render: 1,536 pristine-DOL cases pass.
- Inventory: **1,630 / 2,387 functions verified**, 318,980 verified bytes (**38.69% of game code**), 402 assembly fallbacks (441,140 bytes).
- Reconcile: 38.69% verified, 61.31% remaining.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The goal is not complete: 402 assembly fallbacks remain, and the hard list is still open.
