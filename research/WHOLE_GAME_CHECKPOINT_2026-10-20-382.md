# Whole-game checkpoint 382 — func_800C5264 guarded table scan

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 148-byte routine `func_800C5264()` to `research/whole_routine_candidates.cpp`. It calls `func_800C5384(0)` and returns if the result exceeds `0x3D090`. Otherwise it scans 64 entries of 0x98 bytes from `0x80204EA4`. An entry whose first word is 2 gets `func_800CA394(0x1F, 0x800C4AAC, index)`; the result is stored 0x84 bytes before the entry, and when it is nonzero the entry's first word is cleared and the scan stops.

## Verification

`tools/verify_whole_routine_func_800c5264.py` passes **96 pristine-DOL comparisons**. Gate results are at, above and below `0x3D090`, and worker results are zero or nonzero (a nonzero result stops the scan). `func_800C5384` and `func_800CA394` are intercepted with their arguments recorded in order. The table region from `0x80204E20` is randomized and compared in full. Both call targets are decoded from the DOL and asserted.

Report: `build/research/whole-routine-func-800c5264-verification.json`

## Build and inventory

- All 57 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,553 / 2,385 routines verified**, 304,128 verified bytes (**36.77% of game code**), 477 assembly fallbacks (455,992 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.77%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800C5384` and `func_800CA394` are intercepted, not recovered.
