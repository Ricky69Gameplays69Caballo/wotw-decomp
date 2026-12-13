# Whole-game checkpoint 366 — func_800BF854 bounded event-table append

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Finished the 120-byte routine `func_800BF854(object, flag)`. A candidate for it already existed in `research/whole_routine_candidates.cpp` from an earlier session but had no verifier and was not counted. When `flag` is nonzero it calls `func_800BFC30` with the object. It then resets the count at `0x802583F8+0x10` when it exceeds 0x7F, increments the word at `+0x1C`, stores the object at `+0x32C + count×4`, and advances the count.

A duplicate definition I had just added was removed; the existing one is kept because it passes the object to `func_800BFC30`, as the original does.

## Verification

`tools/verify_whole_routine_func_800bf854.py` passes **76 pristine-DOL comparisons**: counts 0, 1, 0x7E to 0x81 and 0xFFFFFFFF, each with two object values and zero and nonzero flags, plus random cases. `func_800BFC30` (a verified whole routine) is intercepted at its call boundary, and its argument is recorded. The 0x540-byte table block (count, counter and 128-entry array) is compared in full.

Report: `build/research/whole-routine-func-800bf854-verification.json`

## Build and inventory

- All 46 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,542 / 2,385 routines verified**, 302,596 verified bytes (**36.57% of game code**), 488 assembly fallbacks (457,524 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.57%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800BFC30` is intercepted, not re-verified here (it has its own verifier).
