# Whole-game checkpoint 360 — func_800BF25C slot allocator

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 92-byte routine `func_800BF25C` to `research/whole_routine_candidates.cpp`. It reads a counter at `0x80259700` (through `r13`). If the counter equals 15, it calls `func_800BF4C4(0x800F8A48)` and returns 0. Otherwise it stores counter+1 and returns `0x80255078 + counter × 0x338`.

## Verification

`tools/verify_whole_routine_func_800bf25c.py` passes **65 pristine-DOL comparisons**: counter values 0 through 16 plus 48 random words. `func_800BF4C4` is intercepted with its one argument compared. The return value, the event sequence and the counter word are compared. The `r13` small-data base is `0x802613A0` (the displacement `0x8360` is `-0x7CA0`); a first attempt used the wrong base and was caught by the counter comparison.

Report: `build/research/whole-routine-func-800bf25c-verification.json`

## Build and inventory

- All 40 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,536 / 2,385 routines verified**, 302,104 verified bytes (**36.50% of game code**), 494 assembly fallbacks (458,016 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.50%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800BF4C4` is intercepted, not recovered.

## Next work

- Deferred routines from checkpoint 348 that are small enough to attempt; skip any that are too hard.
