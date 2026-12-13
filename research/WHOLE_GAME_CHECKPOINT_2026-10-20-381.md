# Whole-game checkpoint 381 — func_800C91D4 (SDK memcmp)

Date: 2026-10-20  
Target: Tom and Jerry: War of the Whiskers, GameCube GTJE5L revision 0  
Pristine DOL SHA-1: `a88f43e9a1ca1e2c09ad48f106d9341825ac54ab`

## Change

Added the complete 144-byte routine `func_800C91D4(argument1, argument2, argument3)` to `research/whole_routine_candidates.cpp`. It is the SDK `memcmp`: it compares `argument3` bytes and returns the difference of the first mismatching unsigned bytes, or 0 when they are equal. The original has a word-at-a-time fast path for equal words; the candidate is the byte loop, which gives the same result.

## Verification

`tools/verify_whole_routine_func_800c91d4.py` passes **96 pristine-DOL comparisons**: lengths 0 to 64 (including the word-boundary values 3, 4, 5, 7, 8, 9), buffers at aligned and unaligned offsets, equal buffers and buffers differing at one or two random positions. The routine makes no calls and writes no memory, so only the return value is compared.

Report: `build/research/whole-routine-func-800c91d4-verification.json`

## Build and inventory

- All 56 whole-routine verifiers pass against the changed candidate file.
- Run order: build, Kitchen render, inventory, reconciliation. Inventory: **1,552 / 2,385 routines verified**, 303,980 verified bytes (**36.75% of game code**), 478 assembly fallbacks (456,140 bytes).
- Kitchen render verification passes 1,536 cases; 13-input reconciliation passes at 36.75%.
- Pristine DOL SHA-1 re-checked: unchanged.

## Limits

- The build is relocatable and **not a matching DOL**. No boot or gameplay validation was performed.
- The equivalence of the word fast path to the byte loop is established by the differential tests, not by a proof.
