# Whole-game checkpoint 397 — func_800A0F84 record match

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 148-byte routine `func_800A0F84(context, record)` to `research/whole_routine_candidates.cpp`. It returns -4 when the record's first byte is 0xFF. Otherwise it reads the stored pointer at `context+0x10C`; if that pointer is `0x801EFB70` it returns 0. If not, it returns 0 when `func_800C91D4` reports the record's first 4 bytes and next 2 bytes match the stored bytes (checked in that order), and -10 on a mismatch.

## Verification

`tools/verify_whole_routine_func_800a0f84.py` passes **96 pristine-DOL comparisons**. The 0xFF and sentinel cases, exact matches, single-bit mismatches in the 6 compared bytes, and random stored pointers are covered. `func_800C91D4` is intercepted at both DOL call sites (0x800A0FD0 and 0x800A0FE8, decoded and asserted); the interception computes the same byte-difference result in Python from the memory it is given, and the arguments are recorded in order. The return value, the recorded calls, the stored word and the record are compared.

Report: `build/research/whole-routine-func-800a0f84-verification.json`

## Build and inventory

- All 72 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,568 / 2,385 routines verified**, 306,244 verified bytes (**37.04% of game code**), 462 assembly fallbacks (453,876 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 37.04%.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- `func_800C91D4` is intercepted here (it was verified separately); this checkpoint does not recover its call path from the game's own caller.
