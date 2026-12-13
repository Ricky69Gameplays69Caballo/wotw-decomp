# Whole-game checkpoint 388 — func_800BF114 three-word copy and entry loop

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 136-byte routine `func_800BF114(unused, argument2)` to `research/whole_routine_candidates.cpp`. It takes an object from `func_800BF4F8`; if that is null it returns. Otherwise it copies the three words of `argument2` to `object+0x190`, `+0x194` and `+0x198`, and, when the count at `object+0x6C` is nonzero, calls `func_800C59C0(object+0x2C+4×i, argument2)` for each entry, with the count re-read each step.

## Verification

`tools/verify_whole_routine_func_800bf114.py` passes **96 pristine-DOL comparisons**: counts 0 to 255 and a null object source in about 10% of cases, with random object, source and count contents. `func_800BF4F8` is intercepted with a scripted pointer or null. `func_800C59C0` is intercepted with its entry and source-pointer arguments recorded in order. The 0x200-byte object block and the 12-byte source are compared in full. Both call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800bf114-verification.json`

## Build and inventory

- All 63 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,559 / 2,385 routines verified**, 304,956 verified bytes (**36.87% of game code**), 471 assembly fallbacks (455,164 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.87%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- Counts of 256 or more never terminate in the original (8-bit index), so they are outside the checked range.
- `func_800BF4F8` and `func_800C59C0` are intercepted, not recovered.
