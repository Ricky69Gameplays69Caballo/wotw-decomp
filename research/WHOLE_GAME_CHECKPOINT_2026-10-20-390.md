# Whole-game checkpoint 390 — func_800C1894 DVD open with diagnostic and flag branches

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 136-byte routine `func_800C1894(argument)` to `research/whole_routine_candidates.cpp`. It calls `DVDOpen(argument, 0x8020499C)`. On success it reports with `func_800C03A8(0x800F9350, argument)` and returns 0. On failure, if the word at `0x8020499C+0x34` is nonzero it sets the word at `0x80204970` to 1 and returns 1; otherwise it reports with `func_800C03A8(0x800F9364, 0x8020499C)` and returns 0.

## Verification

`tools/verify_whole_routine_func_800c1894.py` passes **96 pristine-DOL comparisons**: arguments zero, a RAM address and random; scripted `DVDOpen` statuses of zero, one, `-1` and random values; and random record flags. `DVDOpen` and `func_800C03A8` are intercepted with ordered calls and their arguments recorded. The return value and the two flag words are compared. Four call sites are decoded from the DOL and asserted.

A first attempt used the wrong `DVDOpen` address (decodes to `0x80092D90`); the verifier caught it before any pass was recorded.

Report: `build/research/whole-routine-func-800c1894-verification.json`

## Build and inventory

- All 65 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,561 / 2,385 routines verified**, 305,224 verified bytes (**36.91% of game code**), 469 assembly fallbacks (454,896 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.91%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `DVDOpen` and `func_800C03A8` are intercepted, not recovered. The DVD file-record layout is referenced by offset only.
