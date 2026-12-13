# Whole-game checkpoint 394 — func_800C59C0 conditional table-row copy

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 148-byte routine `func_800C59C0(argument1, argument2)` to `research/whole_routine_candidates.cpp`. When the flag at `0x80259730` (through `r13`) is nonzero, it reports with `func_800C03A8(0x800F99DC, argument2)` and gets an index from `func_800C4C84(argument1)`. If the index is not negative and the flag word at `0x8020741C+0x5C+100×index` is nonzero, it copies the three words of `argument2` to `0x8020741C+0x20+100×index` (at offsets 0, 4 and 8).

## Verification

`tools/verify_whole_routine_func_800c59c0.py` passes **96 pristine-DOL comparisons**: flag zero and nonzero, scripted indices from -1 to 4, per-row flags of zero, one and two, and random argument records. `func_800C03A8` and `func_800C4C84` are intercepted with their arguments recorded in order. The 0x600-byte table and the 12-byte argument record are compared in full. Both call targets are decoded from the DOL and asserted.

This routine was previously an intercepted callee in `func_800BF114`'s verifier; that verifier still stands, and this one verifies the routine directly.

Report: `build/research/whole-routine-func-800c59c0-verification.json`

## Build and inventory

- All 69 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,565 / 2,385 routines verified**, 305,796 verified bytes (**36.98% of game code**), 465 assembly fallbacks (454,324 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.98%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800C03A8` and `func_800C4C84` are intercepted, not recovered.
