# Whole-game checkpoint 387 — func_800BEFE8 float store and entry loop

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 140-byte routine `func_800BEFE8(argument1, argument2)` (two single-precision floats) to `research/whole_routine_candidates.cpp`. It takes an object from `func_800BF4F8`; if that is null it returns. Otherwise it stores the two floats at `object+0x160` and `object+0x164`, and, when the count at `object+0x6C` is nonzero, calls `func_800C5710(argument1, argument2, object+0x2C+4×i)` for each entry, with the count re-read each step.

## Verification

`tools/verify_whole_routine_func_800befe8.py` passes **96 pristine-DOL comparisons**: single-precision inputs (zero, negative zero, large and random values), counts 0 to 255, and a null object source in about 10% of cases. `func_800BF4F8` is intercepted with a scripted pointer or null. `func_800C5710` is intercepted with its raw float register bits and entry argument recorded in order. The 0x200-byte object block, including the float fields, is compared in full. Both call targets are decoded from the DOL and asserted.

Two findings from the first run:
- A count of 256 or more never terminates in the original: the index is an 8-bit counter, so `index < count` never fails. Those counts are outside the checked range and are documented in the candidate comment and the report scope.
- The first attempt used such counts and failed with "did not return"; the case set was limited to terminating counts.

Report: `build/research/whole-routine-func-800befe8-verification.json`

## Build and inventory

- All 62 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,558 / 2,385 routines verified**, 304,820 verified bytes (**36.86% of game code**), 472 assembly fallbacks (455,300 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.86%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800BF4F8` and `func_800C5710` are intercepted, not recovered.
