# Whole-game checkpoint 383 — func_800CBDB4 signed halfword accumulation

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 148-byte routine `func_800CBDB4(argument)` to `research/whole_routine_candidates.cpp`. It adds nine signed halfwords from the argument block (at `+0x52, +0x54, +0x56, +0x58, +0x5A, +0x5C, +0x5E, +0x60, +0x62`) to nine small-data words (`0x80259E50, E5C, E68, E54, E60, E6C, E58, E64, E70`). The routine makes no calls.

## Verification

`tools/verify_whole_routine_func_800cbdb4.py` passes **96 pristine-DOL comparisons** with random global words and a random argument block (signed halfword fields, including extremes). The nine globals and the argument block are compared in full. The small-data base is `0x802613A0`.

Report: `build/research/whole-routine-func-800cbdb4-verification.json`

## Build and inventory

- All 58 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,554 / 2,385 routines verified**, 304,276 verified bytes (**36.79% of game code**), 476 assembly fallbacks (455,844 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.79%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The nine globals' readers and writers elsewhere in the game are outside this claim.
